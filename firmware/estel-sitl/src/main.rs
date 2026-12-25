//! Software in the loop. The simulator writes one JSON line per control period with what the IMU
//! chip would read; this program does what `estel-fw`'s control task does with it (mounting, then
//! `Core::tick`) and answers with one JSON line: the step bursts for both motors.
//!
//! ```text
//! in:  {"t_ms": 1234, "accel": [3 counts], "gyro": [3 counts], "line": "arm", "drive": "500,500",
//!       "battery_mv": 11400, "driver_ready": true}
//! out: {"enable": true, "left": {"forward": true, "count": 3, "first_ns": 1, "period_ns": 2},
//!       "right": {..}, "mode": "balancing", "tilt": [complementary, kalman, ekf], "rate_rad_s": 0.0,
//!       "wheel_m_s": 0.0, "accel_m_s2": 0.0, "speed_ref_m_s": 0.0, "calibrated": true, "reply": ""}
//! ```
//!
//! `accel` and `gyro` are raw counts on the chip's own axes; without them the IMU did not answer.
//! `line` is a line of the serial console, `drive` a frame from the phone. Everything but `t_ms` is
//! optional. The delay of one period (the bursts play in the next one) belongs to the simulator.
//! It starts as the robot boots: LQR, extended Kalman filter, disarmed.

use std::io::{BufRead, Write};

use estel_core::cli::{self, Command};
use estel_core::{ControllerKind, Core, EstimatorKind, ImuReading};
use estel_imu::{Config, Mounting, Sample};
use estel_stepper::Burst;
use serde_json::{Value, json};

struct Sitl {
    core: Core,
    mounting: Mounting,
}

fn counts(v: &Value) -> Option<[i16; 3]> {
    let axis = |i: usize| v[i].as_i64().and_then(|n| i16::try_from(n).ok());
    Some([axis(0)?, axis(1)?, axis(2)?])
}

fn burst(b: Burst) -> Value {
    json!({"forward": b.forward, "count": b.count, "first_ns": b.first_ns, "period_ns": b.period_ns})
}

impl Sitl {
    /// What the firmware's console task does with a line.
    fn console(&mut self, line: &str, now_ms: u32) -> String {
        match cli::parse(line) {
            Some(Command::Arm) => match self.core.arm(now_ms) {
                Ok(()) => "armed".into(),
                Err(e) => format!("not armed: {}", e.reason()),
            },
            Some(Command::Stop) => {
                self.core.stop();
                "stopped".into()
            }
            Some(Command::Controller(kind)) => {
                self.core.set_controller(kind);
                format!("controller: {kind:?}")
            }
            Some(Command::Estimator(kind)) => {
                self.core.set_estimator(kind);
                format!("filter: {kind:?}")
            }
            Some(Command::Status | Command::Log(_) | Command::Help) => String::new(),
            None => format!("unknown command: {line}"),
        }
    }

    fn cycle(&mut self, v: &Value) -> Result<Value, String> {
        let now = v["t_ms"].as_u64().ok_or("t_ms is missing")? as u32;
        if let Some(mv) = v["battery_mv"].as_u64() {
            self.core.set_battery_mv(u16::try_from(mv).unwrap_or(u16::MAX));
        }
        if let Some(ready) = v["driver_ready"].as_bool() {
            self.core.set_driver_ready(ready);
        }
        let reply = v["line"].as_str().map(|line| self.console(line, now));
        if let Some(frame) = v["drive"].as_str() {
            let stick = estel_link::parse_drive(frame.as_bytes()).map_err(|e| format!("drive: {e:?}"))?;
            self.core.drive(stick, now);
        }
        let reading = counts(&v["accel"]).zip(counts(&v["gyro"])).map(|(accel, gyro)| {
            let r = self.mounting.apply(&Sample { accel, gyro, temp: 0 });
            ImuReading {
                gyro_rad_s: r.gyro_rad_s,
                ax_m_s2: r.ax_m_s2,
                az_m_s2: r.az_m_s2,
            }
        });
        let out = self.core.tick(now, reading);
        let s = self.core.status();
        Ok(json!({
            "enable": out.enable,
            "left": burst(out.left),
            "right": burst(out.right),
            "mode": s.mode.name(),
            "tilt": [s.tilt.complementary, s.tilt.kalman, s.tilt.ekf],
            "rate_rad_s": s.rate_rad_s,
            "wheel_m_s": s.wheel_speed_m_s,
            "accel_m_s2": s.accel_m_s2,
            "speed_ref_m_s": s.speed_ref_m_s,
            "calibrated": self.core.calibrated(),
            "reply": reply,
        }))
    }
}

fn main() {
    let Some(config) = Config::robot() else {
        eprintln!("params.toml asks for an IMU range the MPU-6500 does not have");
        std::process::exit(1);
    };
    let mut sitl = Sitl {
        core: Core::new(ControllerKind::Lqr, EstimatorKind::Ekf),
        mounting: Mounting::robot(config),
    };
    let stdin = std::io::stdin();
    let mut stdout = std::io::stdout().lock();
    for line in stdin.lock().lines() {
        let Ok(line) = line else { break };
        if line.trim().is_empty() {
            continue;
        }
        let answer = serde_json::from_str::<Value>(&line)
            .map_err(|e| e.to_string())
            .and_then(|v| sitl.cycle(&v))
            .unwrap_or_else(|e| json!({ "error": e }));
        if writeln!(stdout, "{answer}")
            .and_then(|()| stdout.flush())
            .is_err()
        {
            break;
        }
    }
}
