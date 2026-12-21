"""Titles and colours of the concepts, apart from the CAD so the renderer needs no CadQuery.
Colours are brand names (kit_colors.BRAND), matched by name prefix, first match wins."""

LOOKS = {
    "a": dict(title="Companion", colors=[
        ("cA_torso", "print_white"), ("cA_head", "print_white"), ("cA_arm", "print_white"),
        ("cA_hip", "print_black"), ("cA_neck", "print_black"), ("cA_visor", "print_black"),
        ("cA_shoulder", "print_black"), ("cA_eyeframe", "print_orange"), ("cA_cover", "print_orange"),
        ("cA_caps", "print_iceblue"), ("cA_ear", "print_iceblue"), ("cA_pad", "tpu_black"), ("cA_skid", "tpu_black"),
        ("cA_pack", "print_white")]),
    "b": dict(title="Monowheel", colors=[
        ("cB_spine", "print_white"), ("cB_cowl", "print_white"), ("cB_pod", "print_white"), ("cB_armour", "print_white"), ("cB_fender", "print_white"),
        ("cB_saddle", "print_black"), ("cB_strut", "print_black"), ("cB_lens", "print_black"), ("cB_bracket", "print_black"),
        ("cB_hubcap", "print_orange"), ("cB_frame", "print_orange"),
        ("cB_tail", "tpu_black"), ("cB_bar", "tpu_black"), ("cB_tip", "print_yellow")]),
    "c": dict(title="Sentinel", colors=[
        ("cC_torso", "print_white"), ("cC_helmet", "print_white"),
        ("cC_hip", "print_black"), ("cC_neck", "print_black"), ("cC_visor", "print_black"), ("cC_shoulder", "print_black"),
        ("cC_antenna", "print_black"), ("cC_guard", "print_red"), ("cC_hubcap", "print_red"), ("cC_feet", "tpu_black"),
        ("cC_light", "print_iceblue"), ("cC_tip", "print_yellow")]),
}
