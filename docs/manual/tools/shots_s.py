"""Pictures for chapter F, the Lantern shell. Drawn from the shell's own assembly STEP
(hardware/cad/estel-shell-assembly.step, written by hardware/cad/build.py), which this module turns
into meshes itself: the kit's build.sh reads one STEP, the bare robot's. The colour picture at the
head of the chapter (img/hero-shell-color.png) is a Blender render: docs/design/work/shell-d/run.sh."""
import os
import subprocess
import sys
import tempfile

import scene
from PIL import Image
from shots_a import VIEW, shot

STEP = os.path.join("hardware", "cad", "estel-shell-assembly.step")
BACK = (-1, -1.3, 0.7)                                          # from the back right, a little above
BARE = ("side_plate_* ref_motor_* scr8_motor_* scr10_tray_* battery_tray_1 ins_tray_* deck_1 ins_deck_* ins_clamp_* "
        "pcb_proto pcb_esp32* pcb_tmc_* pcb_buck* blk_* board_clamp_* scr8_clamp_* top_plate_1 ins_top_* ins_bumper_* "
        "pcb_imu* m2_imu_* bat_lipo* ref_strap_* wheel_L wheel_R tyre_* scr10_wheel_* ins_wheel_* ins_door_*")
NECK = "sh_neck ins_neck_* scr8_foot_* ref_switch*"
SHOULDERS = "sh_shoulder_plate_* ins_arm_* scr16_shoulder_*"
TORSO = "sh_torso sh_band_chest sh_band_crown sh_band_back sh_window_bezel_* sh_fender_* m2_fender_*"
ARM_R = "sh_arm_R sh_hand_pad_R sh_forearm_R"
ARMS = ("sh_arm_* sh_hand_pad_* sh_forearm_* sh_pauldron_* sh_elbow_joint_* sh_elbow_cap_* scr10_arm_* m2_guard_* "
        "m2_elbow_*")
DOOR = "sh_battery_door sh_belly sh_belly_band sh_hazard*"
REAR = DOOR + " scr8_door_* sh_backpack sh_skid sh_stencil_p1* scr10_pack_*"
VISOR = "sh_visor pcb_oled_* m2_oled_* sh_lens_hood_* scr8_chin_*"
HELMET = "sh_head ins_head_* sh_head_band sh_lens_pod sh_lens_ring sh_antenna* sh_stencil_e01* sh_voice_box"
HEAD = VISOR + " " + HELMET + " scr8_head_* sh_sleeve"

THUMBS = {  # picture name -> (patterns, view)
    "torso": ("sh_torso", VIEW), "band": ("sh_band_chest", VIEW), "window_bezel": ("sh_window_bezel_R", VIEW),
    "fender": ("sh_fender_R", VIEW), "belly": ("sh_belly sh_belly_band", VIEW), "hazard": ("sh_hazard*", VIEW),
    "battery_door": ("sh_battery_door", VIEW), "backpack": ("sh_backpack", BACK), "skid": ("sh_skid", BACK),
    "stencil_p1": ("sh_stencil_p1*", BACK), "shoulder_plate": ("sh_shoulder_plate_R", VIEW),
    "arm": ("sh_arm_R", VIEW), "hand_pad": ("sh_hand_pad_R", VIEW), "pauldron": ("sh_pauldron_R", VIEW),
    "elbow_joint": ("sh_elbow_joint_R", VIEW), "elbow_cap": ("sh_elbow_cap_R", VIEW),
    "forearm": ("sh_forearm_R", VIEW), "wheel_cover": ("sh_wheel_cover_R", VIEW), "neck": ("sh_neck", VIEW),
    "visor": ("sh_visor", VIEW), "lens_hood": ("sh_lens_hood_R", VIEW), "head": ("sh_head", VIEW),
    "head_band": ("sh_head_band", VIEW), "lens_pod": ("sh_lens_pod sh_lens_ring", (0.3, 1, 0.4)),
    "antenna": ("sh_antenna*", VIEW), "stencil_e01": ("sh_stencil_e01*", (0.3, 1, 0.4)),
    "sleeve": ("sh_sleeve", BACK), "voice_box": ("sh_voice_box", VIEW),
    "name_plate": ("sh_name_plate*", VIEW), "model_plate": ("sh_model_plate*", BACK),
    "oled": ("pcb_oled_R*", BACK), "m2cs": ("m2_cover_R_1", VIEW), "m2": ("m2_guard_1_R", VIEW),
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
    o = lambda n: os.path.join(out, n + ".png")  # noqa: E731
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
         view=(1, -1.3, -0.7), size=(1000, 1100), labels=[("bosses: from below", (6, -34, 204), (200, 90))])
    side_by_side([os.path.join(tmp, "neck.png"), os.path.join(tmp, "head.png")], o("f2"))

    # F3, F4: neck, shoulder plates
    shot(P, o("f3"), old=BARE, view=VIEW, size=(1500, 1300),
         new=[("sh_neck ins_neck_*", (0, 0, 45)), ("scr8_foot_*", (0, 0, 95), (0, 0, 0), "none"),
              ("ref_switch*", (0, 0, 120))],
         labels=[("on the four bumper inserts", (0, -31, 152), (260, 60))])
    shot(P, o("f4"), old=BARE + " " + NECK, view=VIEW, size=(1500, 1300),
         new=[("sh_shoulder_plate_R ins_arm_R_*", (0, -40, 0)), ("scr16_shoulder_R_*", (0, -80, 0), (0, 0, 0), "none")],
         labels=[("M3 x 16 instead of the M3 x 10", (32, -110, 146), (120, -120))])

    # F5, F6: the torso dressed on the bench, then on the robot
    shot(P, o("f5"), old="sh_torso sh_window_bezel_L sh_fender_L", view=VIEW, size=(1600, 1400),
         new=[("sh_band_chest", (45, 0, 20)), ("sh_band_crown", (0, 0, 40)), ("sh_band_back", (-30, 0, 45)),
              ("sh_window_bezel_R", (0, -35, 0)), ("sh_fender_R", (0, -55, -10))],
         labels=[("two M2 from inside", (0, -82, 140), (220, -150))])
    shot(P, o("f6"), old=BARE + " " + NECK + " " + SHOULDERS, view=VIEW, size=(1500, 1400),
         new=[(TORSO, (0, 0, 80))])
    built = BARE + " " + NECK + " " + SHOULDERS + " " + TORSO

    # F7: arms
    left = ARMS.replace("_*", "_L*").replace("m2_guard_L*", "m2_guard_*_L").replace("m2_elbow_L*", "m2_elbow_*_L")
    shot(P, o("f7"), old=built + " " + left, view=VIEW, size=(1600, 1400),
         new=[(ARM_R, (0, -45, 0)), ("scr10_arm_R_*", (0, -80, 0), (0, 0, 0), "none"),
              ("sh_pauldron_R", (0, -100, 0)), ("m2_guard_*_R", (0, -125, 0), (0, 0, 0), "none"),
              ("sh_elbow_joint_R sh_elbow_cap_R", (0, -90, 0)), ("m2_elbow_*_R", (0, -115, 0), (0, 0, 0), "none")],
         labels=[("tenon into the shoulder boss", (0, -80, 152), (-430, -140))])
    built += " " + ARMS

    # F8: battery door with its armour, backpack
    shot(P, o("f8"), old=built, view=(1.2, -1.2, 0.55), size=(1600, 1300),
         new=[(DOOR, (45, 0, 0)), ("scr8_door_*", (75, 0, 0), (0, 0, 0), "none"),
              ("sh_backpack sh_skid sh_stencil_p1*", (-45, 0, 0)), ("scr10_pack_*", (-95, 0, 0), (0, 0, 0), "none")])

    # F9 to F11: the eyes, the head, the wheel covers and the plates
    shot(P, o("f9"), old="sh_visor", view=BACK, size=(1400, 1150),
         new=[("pcb_oled_*", (-25, 0, 0)), ("m2_oled_*", (-50, 0, 0), (0, 0, 0), "none"),
              ("sh_lens_hood_*", (40, 0, 0))],
         labels=[("right eye: address 0x3D", (5, -18, 223), (200, 120))])
    shot(P, o("f10"), old=built + " " + REAR, view=VIEW, size=(1500, 1600),
         new=[(VISOR, (0, 0, 40)), ("sh_sleeve", (0, 0, 40)), (HELMET, (0, 0, 95)),
              ("scr8_head_*", (0, 0, -18), (0, 0, 0), "none")],
         labels=[("eye wires in the split loom", (-40, 22, 250), (-330, -80))])
    shot(P, o("f11"), old=built + " " + REAR + " " + HEAD, view=VIEW, size=(1500, 1400),
         new=[("sh_wheel_cover_R", (0, -40, 0)), ("m2_cover_R_*", (0, -70, 0), (0, 0, 0), "none"),
              ("sh_name_plate*", (40, 0, 0))])
