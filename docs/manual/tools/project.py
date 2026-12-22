"""What this manual is about. Everything project-specific that the shared tools need lives here."""
NAME = "E.S.T.E.L."
SUBTITLE = "A two-wheel robot that balances on stepper motors"
SUMMARY = ("Two NEMA 17 steppers, two TMC2209 drivers, an IMU and an ESP32 in a printed frame that stands on two "
           "wheels. 13 printed pieces and one test piece, 30 M3 screws, 22 heat-set inserts; chapter F adds the "
           "Lantern shell, 45 more printed pieces. The robot in these "
           "pictures has not been built yet: the manual is drawn from the CAD so the build finds its mistakes on "
           "paper first.")
AUTHOR = "Juan Manuel Young Hoyos"
HANDLE = "@Youngermaster"
VERSION = "0.1"
PLACE_DATE = "Medellín, December 2026"
REPO = "https://github.com/Project-Olivaw/estel"
KEYWORDS = "3D printing, self-balancing robot, inverted pendulum, LQR, Kalman filter, ESP32, TMC2209, Rust"
PDF = "estel-assembly-manual.pdf"
STEP = "hardware/cad/estel-assembly.step"            # from the repository root

# (label, link, what is there)
LINKS = [
    ("This robot", REPO, "This robot: CAD, firmware, simulator, derivations, this manual"),
    ("Build guide", REPO + "/tree/master/docs", "The guide: parts, wiring, flashing, bring-up, tuning"),
    ("Project Olivaw", "https://github.com/Project-Olivaw", "Everything else in Project Olivaw"),
]
FACTS = [("Pieces", "13 printed, 2 NEMA 17, 2 TMC2209, ESP32, IMU, 3S LiPo; the shell: 45 printed, 2 OLED"),
         ("Status", "Designed and simulated. Not built yet.")]

CONTENT_MODULES = ["content_a", "content_b", "content_s"]
SHOT_MODULES = ["shots_a", "shots_b", "shots_s"]

# part-name prefix -> colour, first match wins. Printed parts take the brand's printed colours (body white,
# the top plate and the board clamps orange, what turns and the test piece black, TPU black); bought parts
# are the makerkit's library models and keep their real colours. Screws, washers and inserts: the kit.
COLORS = [
    # the Lantern shell (hardware/cad/shell*.py): body white, structure and visor black, orange for the band, the
    # pauldrons, the wheel covers and the letters, ice blue for the hoods, bezels and caps, black TPU at the floor
    ("sh_name_plate_letters", "print_orange"), ("sh_model_plate_letters", "print_orange"),
    ("sh_stencil_e01_letters", "print_black"), ("sh_stencil_p1_letters", "print_black"),
    ("sh_stencil", "print_white"), ("sh_hazard_stripes", "print_yellow"), ("sh_hazard", "print_black"),
    ("sh_antenna_tip", "print_red"), ("sh_antenna_socket", "print_black"), ("sh_antenna", "tpu_black"),
    ("sh_torso", "print_white"), ("sh_head_band", "print_orange"), ("sh_head", "print_white"),
    ("sh_arm", "print_white"), ("sh_backpack", "print_white"), ("sh_belly_band", "print_orange"),
    ("sh_belly", "print_white"), ("sh_fender", "print_white"),
    ("sh_battery_door", "print_black"), ("sh_neck", "print_black"), ("sh_visor", "print_black"),
    ("sh_shoulder_plate", "print_black"), ("sh_name_plate", "print_black"), ("sh_model_plate", "print_black"),
    ("sh_elbow_joint", "print_black"), ("sh_forearm", "print_black"), ("sh_lens_pod", "print_black"),
    ("sh_voice_box", "print_black"), ("sh_sleeve", "#26292d"),
    ("sh_band", "print_orange"), ("sh_pauldron", "print_orange"), ("sh_wheel_cover", "print_orange"),
    ("sh_lens_hood", "print_iceblue"), ("sh_lens_ring", "print_iceblue"), ("sh_window_bezel", "print_iceblue"),
    ("sh_elbow_cap", "print_iceblue"),
    ("sh_hand_pad", "tpu_black"), ("sh_skid", "tpu_black"),
    ("side_plate", "print_white"), ("battery_tray", "print_white"), ("deck", "print_white"),
    ("top_plate", "print_orange"), ("board_clamp", "print_orange"),
    ("bumper", "tpu_black"), ("tyre", "tpu_black"), ("wheel", "print_black"), ("fit_hub", "print_black"),
    ("ref_strap", "#3b4652"), ("pcb_proto", "#3c8d5a"), ("blk_cap", "#3b4652"), ("blk_", "#2b3340"),
    ("m2_", "#2e9e4f"),
]
