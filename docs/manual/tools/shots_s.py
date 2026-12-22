"""Pictures for chapter F, the Companion shell. Drawn from the shell's own assembly STEP
(hardware/cad/pendulo-shell-assembly.step, written by hardware/cad/build.py), which this module turns
into meshes itself: the kit's build.sh reads one STEP, the bare robot's."""
import os
import subprocess
import sys
import tempfile

import scene
from PIL import Image
from shots_a import VIEW, shot

STEP = os.path.join("hardware", "cad", "pendulo-shell-assembly.step")
BACK = (-1, -1.3, 0.7)                                          # from the back right, a little above
BARE = ("side_plate_* ref_motor_* scr8_motor_* scr10_tray_* battery_tray_1 ins_tray_* deck_1 ins_deck_* ins_clamp_* "
        "pcb_proto pcb_esp32* pcb_tmc_* pcb_buck* blk_* board_clamp_* scr8_clamp_* top_plate_1 ins_top_* ins_bumper_* "
        "pcb_imu* m2_imu_* bat_lipo* ref_strap_* wheel_L wheel_R tyre_* scr10_wheel_* ins_wheel_* ins_door_*")
NECK = "sh_neck ins_neck_* scr8_foot_* ref_switch*"
SHOULDERS = "sh_shoulder_plate_* ins_arm_* scr16_shoulder_*"
ARMS = "sh_arm_* sh_hand_pad_* sh_elbow_cap_* sh_shoulder_cap_* scr10_arm_*"
REAR = "sh_battery_door scr8_door_* sh_backpack sh_skid scr10_pack_*"
FACE = "sh_face pcb_oled_* m2_oled_* sh_eye_frame_* scr8_chin_*"
HEAD = "sh_head ins_head_* sh_ear_* scr8_head_*"

THUMBS = {  # picture name -> (patterns, view)
    "torso": ("sh_torso", VIEW), "battery_door": ("sh_battery_door", VIEW), "backpack": ("sh_backpack", BACK),
    "skid": ("sh_skid", BACK), "shoulder_plate": ("sh_shoulder_plate_R", VIEW), "arm": ("sh_arm_R", VIEW),
    "hand_pad": ("sh_hand_pad_R", VIEW), "shoulder_cap": ("sh_shoulder_cap_R", VIEW),
    "elbow_cap": ("sh_elbow_cap_R", VIEW), "wheel_cover": ("sh_wheel_cover_R", VIEW), "neck": ("sh_neck", VIEW),
    "head": ("sh_head", VIEW), "face": ("sh_face", BACK), "eye_frame": ("sh_eye_frame_R", VIEW),
    "ear": ("sh_ear_R", VIEW), "name_plate": ("sh_name_plate*", VIEW), "model_plate": ("sh_model_plate*", BACK),
    "oled": ("pcb_oled_R*", BACK), "m2cs": ("m2_cover_R_1", VIEW),
}


def meshes(root):
    """The shell assembly as meshes, with the kit's own converter."""
    tmp = tempfile.mkdtemp()
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "step2mesh.py"), os.path.join(root, STEP), tmp],
                   check=True, stdout=subprocess.DEVNULL)
    return scene.load(tmp)


def side_by_side(files, out, gap=60):
    """Two pictures in one, bottoms aligned: one step's picture."""
    ims = [Image.open(f).convert("RGB") for f in files]
    h = max(im.height for im in ims)
    sheet = Image.new("RGB", (sum(im.width for im in ims) + gap * (len(ims) - 1), h), "white")
    x = 0
    for im in ims:
        sheet.paste(im, (x, h - im.height))
        x += im.width + gap
    sheet.save(out)


def render(_P, out, root):
    P = meshes(root)
    o = lambda n: os.path.join(out, n + ".png")
    shot(P, o("hero-shell"), old="*", pale=False, view=VIEW, size=(1700, 1500))
    shot(P, o("s-back"), old="*", pale=False, view=BACK, size=(1500, 1300))
    for name, (pat, view) in THUMBS.items():
        shot(P, o("part-sh_" + name), old=pat, pale=False, view=view, size=(700, 600))

    # F1, F2: inserts
    shot(P, o("f1"), old="sh_shoulder_plate_L sh_shoulder_plate_R battery_tray_1 ins_tray_*",
         new=[("ins_arm_L_*", (0, 26, 0), (0, 0, 0), "each"), ("ins_arm_R_*", (0, -26, 0), (0, 0, 0), "each"),
              ("ins_door_F_*", (26, 0, 0), (0, 0, 0), "each"), ("ins_door_B_*", (-26, 0, 0), (0, 0, 0), "each")],
         view=(1.3, -1.0, 0.5), size=(1500, 1150),
         labels=[("door bosses, under the tray", (38, -22, 62), (250, 90))])
    tmp = tempfile.mkdtemp()
    shot(P, os.path.join(tmp, "neck.png"), old="sh_neck", new=[("ins_neck_*", (0, 0, 24), (0, 0, 0), "each")],
         view=VIEW, size=(1000, 1100), labels=[("flange: from above", (-14, 10, 201), (-280, -60))])
    shot(P, os.path.join(tmp, "head.png"), old="sh_head", new=[("ins_head_*", (0, 0, -26), (0, 0, 0), "each")],
         view=(1, -1.3, -0.7), size=(1000, 1100), labels=[("bosses: from below", (8, -34, 204), (200, 90))])
    side_by_side([os.path.join(tmp, "neck.png"), os.path.join(tmp, "head.png")], o("f2"))

    # F3 to F6: neck, shoulders, torso, arms
    shot(P, o("f3"), old=BARE, view=VIEW, size=(1500, 1300),
         new=[("sh_neck ins_neck_*", (0, 0, 45)), ("scr8_foot_*", (0, 0, 95), (0, 0, 0), "none"),
              ("ref_switch*", (0, 0, 120))],
         labels=[("on the four bumper inserts", (0, -31, 152), (260, 60))])
    shot(P, o("f4"), old=BARE + " " + NECK, view=VIEW, size=(1500, 1300),
         new=[("sh_shoulder_plate_R ins_arm_R_*", (0, -40, 0)), ("scr16_shoulder_R_*", (0, -80, 0), (0, 0, 0), "none")],
         labels=[("M3 x 16 instead of the M3 x 10", (32, -110, 146), (120, -120))])
    shot(P, o("f5"), old=BARE + " " + NECK + " " + SHOULDERS, view=VIEW, size=(1500, 1400),
         new=[("sh_torso", (0, 0, 80))])
    shot(P, o("f6"), old=BARE + " " + NECK + " " + SHOULDERS + " sh_torso sh_arm_L sh_hand_pad_L sh_elbow_cap_L "
         "sh_shoulder_cap_L scr10_arm_L_*", view=VIEW, size=(1600, 1400),
         new=[("sh_arm_R sh_hand_pad_R sh_elbow_cap_R", (0, -45, 0)), ("scr10_arm_R_*", (0, -80, 0), (0, 0, 0), "none"),
              ("sh_shoulder_cap_R", (0, -95, 0))],
         labels=[("tenon into the shoulder boss", (0, -80, 152), (-430, -140))])
    built = BARE + " " + NECK + " " + SHOULDERS + " sh_torso " + ARMS

    # F7: battery door and backpack
    shot(P, o("f7"), old=built, view=(-1.2, -1.2, 0.55), size=(1600, 1300),
         new=[("sh_battery_door", (40, 0, 0)), ("scr8_door_*", (70, 0, 0), (0, 0, 0), "none"),
              ("sh_backpack sh_skid", (-45, 0, 0)), ("scr10_pack_*", (-95, 0, 0), (0, 0, 0), "none")])

    # F8 to F10: the face, the head, the wheel covers
    shot(P, o("f8"), old="sh_face", view=BACK, size=(1400, 1150),
         new=[("pcb_oled_*", (-25, 0, 0)), ("m2_oled_*", (-50, 0, 0), (0, 0, 0), "none"),
              ("sh_eye_frame_*", (40, 0, 0))],
         labels=[("right eye: address 0x3D", (5, -16, 223), (200, 120))])
    shot(P, o("f9"), old=built + " sh_battery_door sh_backpack sh_skid", view=VIEW, size=(1500, 1500),
         new=[("sh_face pcb_oled_* m2_oled_* sh_eye_frame_*", (0, 0, 40)), ("scr8_chin_*", (0, 0, 75), (0, 0, 0), "none"),
              ("sh_head ins_head_* sh_ear_*", (0, 0, 95)), ("scr8_head_*", (0, 0, -18), (0, 0, 0), "none")])
    shot(P, o("f10"), old=built + " " + REAR + " " + FACE + " " + HEAD, view=VIEW, size=(1500, 1400),
         new=[("sh_wheel_cover_R", (0, -40, 0)), ("m2_cover_R_*", (0, -70, 0), (0, 0, 0), "none"),
              ("sh_name_plate*", (40, 0, 0))])
