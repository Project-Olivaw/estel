/**
 * The whole video as data. A `slot` is a piece of footage: it shows a placeholder until
 * footage/<id>.mp4 exists. A `card` is drawn in code. Build steps come from the assembly manual
 * (docs/manual/steps.json), so the video and the manual cannot drift apart.
 *
 * No clip exists yet: the robot has not been built. Every slot renders as its placeholder.
 */
import stepsJson from "../../docs/manual/steps.json";
import { C } from "./kit/theme";
import { Seg, Step, card, slot, stepSegments } from "./kit/types";

/** What to film and what to say for each manual step. Steps not listed are left out of the video. */
const SHOTS: Record<string, [film: string, say: string]> = {
  T1: ["Push the test hub onto the motor shaft, try to rock it and to turn it", "Before the wheels, one small print. It must slide on by hand and must not turn."],
  A1: ["Soldering iron pushing one insert into the end of a cross member, close-up, then the three parts with all twelve", "Twenty-two heat-set inserts. Set them all before you build."],
  A4: ["Insert into the side of a wheel hub, then look through the bore", "The one in each hub holds the set screw. Keep the bore clear."],
  B1: ["Stretch a tyre over a wheel, from the side", "The tyres print one millimetre small, so they grip."],
  C1: ["Top view: lay the wired board on the deck, USB to the left", "All the electronics are on one board, tested on the bench first."],
  C2: ["Two clamps on, four screws, top view", ""],
  D1: ["Motor on its back, plate over it, four screws, top view", "A motor on each side plate. Short screws: the threads are shallow."],
  D2: ["Tray upside down, IMU on, two small screws, close-up", "The sensor sits low, under the battery, close to the axle."],
  D3: ["Three cross members standing on end, lower the left plate, six screws", "Three cross members between two plates."],
  D4: ["Turn it over, feed the cables through the notches, second plate, six screws", ""],
  D5: ["Bumpers on, then push the switch in until it clicks", "Soft bumpers on top. That is where it lands."],
  E1: ["Slide the battery in from the front", "Battery in from the front."],
  E2: ["Close both straps, shake the robot", "It must not move: a loose pack shifts the balance point."],
  E3: ["Wheel onto the shaft, hex key as a 3 mm gauge, tighten the set screw", "Wheels on, set screw on the flat. That is the build."],
  F4: ["Swap the four frame screws on one side for the shoulder plate's M3 x 16, two at a time", "The shell bolts on. Nothing of the frame is reprinted."],
  F5: ["On the bench: glue the three orange band pieces on the torso, then a fender on each side, two screws from inside", "The orange band is three separate prints, glued in line. No paint anywhere."],
  F6: ["Lower the torso over the neck until it sits on the frame, side on", "The torso just sits there. The arms are what hold it."],
  F7: ["Arm hub through the torso, tenon into the boss, two screws, then the pauldron's six screws over them", "Each arm is a parking stand. When it falls forward, it lands on its hands."],
  F8: ["Battery door with its armour on the front, two screws; backpack and skid on the back", "The battery still comes out the front: two screws and the door."],
  F9: ["Close-up: two OLEDs onto the visor's posts, then the ice-blue lens hoods", "Two small screens for eyes. One of them gets a new address."],
  F10: ["Visor onto the neck, then the helmet over it, four screws from under the chin; the antenna clicks in", "The helmet goes over the visor. The eye wires run down the split loom."],
  F11: ["Wheel covers in, then glue the E.S.T.E.L. plate on the chest. Slow turn of the finished robot", "Plates on. That is ESTEL with its shell."],
};

/** Trims for step clips once the footage exists: seconds inside the clip. Example: d1: { in: 2, out: 14 }. */
const TRIMS: Record<string, { in?: number; out?: number; mute?: boolean }> = {};

const CHAPTER: Record<string, [name: string, makes: string]> = {
  T: ["Fit test", "one small print first"],
  A: ["Inserts", "22 inserts in five parts"],
  B: ["Wheels", "two wheels, two tyres"],
  C: ["Deck", "the wired board, clamped"],
  D: ["Frame", "motors, sensor, plates, bumpers"],
  E: ["Finish", "battery, straps, wheels"],
  F: ["Lantern shell", "45 more printed pieces, bolted and glued on"],
};

const steps = stepsJson as Step[];
const bare = steps.filter((s) => s.id[0] !== "F");
/** The shell goes on once the bare robot balances, so its chapter comes after the first balance. */
const shellBuild = stepSegments(steps.filter((s) => s.id[0] === "F"), { shots: SHOTS, chapters: CHAPTER, trims: TRIMS });

const builds = stepSegments(bare, {
  shots: SHOTS,
  chapters: CHAPTER,
  noCard: ["T"],
  trims: TRIMS,
  after: {
    C2: [
      card("wiring", "Deck", "pairs", "Wiring", "", 14, "Two wires per motor for step and direction, one shared enable, and one wire that configures both drivers. The full diagram is in the repository.", {
        pairs: {
          left: "ESP32",
          right: "TMC2209",
          rows: [["GPIO 25", "STEP left", C.yellow], ["GPIO 26", "DIR left", C.blue], ["GPIO 32", "STEP right", C.yellow], ["GPIO 33", "DIR right", C.blue], ["GPIO 27", "EN, both", C.gray], ["GPIO 17 + 16", "UART, both", C.orange]],
          note: "Battery → switch → fuse → both drivers and the 5 V buck · 470 µF at each driver · IMU on GPIO 21 and 22 · all grounds together",
        },
      }),
      card("steps", "Deck", "figure", "One pulse, one microstep", "", 9, "Every pulse on STEP is one microstep, sixteen hundred to a turn. The rate is the speed, and it may only grow as fast as the wheels are allowed to accelerate.", { figure: "steps" }),
    ],
  },
});

export const TIMELINE: Seg[] = [
  slot({ id: "hook", chapter: "Intro", secs: 12, film: "The finished robot standing on its own. A hand pushes it, it rolls back and recovers. Low angle, side on", say: "This robot is always falling. It stays up because it does the maths in time. Here is the maths, and the build." }),
  card("title", "Intro", "title", "E.S.T.E.L.", "Full build guide", 5),
  card("how", "How it works", "how", "How it balances", "", 24, "Leave it alone and it is on the floor in under a second. So the wheels drive under the fall, two hundred and fifty times a second. I wrote two controllers for it, a PID cascade and an LQR, and derived both on paper before any code."),
  card("push-fig", "How it works", "figure", "Wheels under the fall", "", 6, "A push tips it forward. The wheels run under the fall, lean it back, and bring it home. This is the model, not a recording.", { figure: "balance" }),
  card("tilt-fig", "How it works", "figure", "Gyro for the fast, gravity for the slow", "", 9, "To know its tilt it mixes two sensors. The gyro is quick but drifts. The accelerometer never drifts but jumps every time the robot speeds up. The filter keeps the good half of each.", { figure: "tilt" }),
  card("parts", "Parts", "parts", "What you need", "13 printed pieces, 45 for the shell", 12, "Thirteen printed pieces, two stepper motors with their drivers, an ESP32, a motion sensor and a battery. The shell adds forty-five more, later. Files and the manual are free, link below."),
  slot({ id: "print", chapter: "Parts", title: "Printing", film: "Printer timelapse, or the bed with the two side plates", say: "Frame in PETG, the orange parts in PLA, tyres and bumpers in TPU. Nothing needs supports." }),
  ...builds,
  slot({ id: "bench", chapter: "First balance", title: "Wheels in the air", secs: 12, film: "Robot held up, wheels off the ground. Arm it, lean it forward and back: the wheels follow. Then type stop", say: "First test with the wheels in the air. Lean it forward and the wheels must turn forward. If they do not, flip one number, not a wire." }),
  slot({ id: "balance", chapter: "First balance", title: "First balance", secs: 14, film: "On the floor with a slack tether. Hold it upright, let go slowly. Wide shot", say: "On the floor, on a string. Hold it upright, let go." }),
  slot({ id: "push", chapter: "PID vs LQR", title: "Push test", secs: 14, film: "A 100 g mass on a string swung against the top plate, once with pid and once with lqr. Same height, side on", say: "The same push, with each controller." }),
  slot({ id: "compare", chapter: "PID vs LQR", title: "What the log says", secs: 14, film: "Screen recording: the measured tilt of both controllers plotted over the simulator's prediction", say: "And here is what I predicted before building it, against what it does." }),
  ...shellBuild,
  slot({ id: "shell-park", chapter: "Lantern shell", title: "Parking on the hands", secs: 10, film: "Shell on, motors armed. Tip it forward past 45 degrees: the motors cut and it rests on its hands. Same backwards onto the skid", say: "Past forty-five degrees the motors cut, and it parks on its hands, or on the skid behind." }),
  card("end", "Lantern shell", "end", "Build your own", "", 10, "Everything is on GitHub: models, manual, firmware, simulator and every derivation. If you build one, show me."),
];
