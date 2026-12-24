# Print it

**Sliced, not printed yet.** The robot has not been built.

Open a file in [OrcaSlicer](https://github.com/SoftFever/OrcaSlicer), slice, upload, print. The settings are inside, for a Creality Ender-3 V3 KE with a 0.4 mm nozzle; with another printer, pick yours after opening. Print in the order of the numbers, and never scale a part. Grams and times are the slicer's, supports included.

| Spool | Grams | Beds |
| --- | --- | --- |
| black PETG | 126 | 3 |
| black PLA+ | 40 | 5 |
| black TPU 95A | 62 | 2 |
| ice blue Matte PLA | 4 | 1 |
| orange PLA+ | 72 | 2 |
| red PETG | 0 | 1 |
| white PLA+ | 72 | 3 |
| white Rapid PETG | 217 | 3 |
| **All** | **594** | **20, 33h 09m** |

## 1 fit test

Print this first and try it on the real motor shaft, before the two wheels.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/01-fit-test.3mf](black-petg/01-fit-test.3mf) | fit_hub | Olivaw Fit 0.20mm | black PETG, 3 g | 0h 13m |

## 2 frame

The bare robot. Build it, balance it and weigh it before the shell.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/02-frame.3mf](black-petg/02-frame.3mf) | 2 x wheel | Olivaw Fit 0.20mm | black PETG, 77 g | 4h 20m |
| [black-tpu-95a/03-frame.3mf](black-tpu-95a/03-frame.3mf) | 2 x tyre, 2 x bumper | Olivaw Flex 0.20mm TPU | black TPU 95A, 58 g | 5h 37m |
| [orange-pla/04-frame.3mf](orange-pla/04-frame.3mf) | top_plate, 2 x board_clamp | Olivaw Strong 0.20mm | orange PLA+, 46 g | 1h 58m |
| [white-rapid-petg/05-frame-1.3mf](white-rapid-petg/05-frame-1.3mf) | 2 x side_plate | Olivaw Strong 0.20mm | white Rapid PETG, 66 g | 2h 36m |
| [white-rapid-petg/06-frame-2.3mf](white-rapid-petg/06-frame-2.3mf) | battery_tray, deck | Olivaw Strong 0.20mm | white Rapid PETG, 70 g | 2h 49m |

## 3 shell

The Lantern shell (manual, chapter F), after the bare robot balances. Measure the eye modules before the visor.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-petg/07-shell.3mf](black-petg/07-shell.3mf) | neck, 2 x shoulder_plate | Olivaw Strong 0.20mm | black PETG, 46 g | 2h 30m |
| [black-pla/08-shell.3mf](black-pla/08-shell.3mf) | battery_door | Olivaw Fast 0.28mm | black PLA+, 10 g | 0h 19m |
| [black-pla/09-shell.3mf](black-pla/09-shell.3mf) | visor, 2 x forearm, 2 x elbow_joint, lens_pod, antenna_socket | Olivaw Fine 0.12mm | black PLA+, 19 g | 1h 48m |
| [black-pla/10-shell-pause-for-orange-pla.3mf](black-pla/10-shell-pause-for-orange-pla.3mf) | name_plate, model_plate **The printer pauses at 1.2 mm: change to orange PLA+, then resume.** | Olivaw Fine 0.12mm | black PLA+, 4 g | 0h 16m |
| [black-pla/11-shell-pause-for-yellow-matte-pla.3mf](black-pla/11-shell-pause-for-yellow-matte-pla.3mf) | hazard **The printer pauses at 1.2 mm: change to yellow Matte PLA, then resume.** | Olivaw Fine 0.12mm | black PLA+, 1 g | 0h 04m |
| [black-tpu-95a/12-shell.3mf](black-tpu-95a/12-shell.3mf) | 2 x hand_pad, skid, antenna | Olivaw Flex 0.20mm TPU | black TPU 95A, 4 g | 0h 31m |
| [ice-blue-matte-pla/13-shell.3mf](ice-blue-matte-pla/13-shell.3mf) | 2 x window_bezel, 2 x lens_hood, lens_ring, 2 x elbow_cap | Olivaw Fine 0.12mm | ice blue Matte PLA, 4 g | 0h 20m |
| [orange-pla/14-shell.3mf](orange-pla/14-shell.3mf) | 2 x wheel_cover, 2 x pauldron, band_back, band_chest, head_band, belly_band, band_crown | Olivaw Fine 0.12mm | orange PLA+, 26 g | 2h 04m |
| [red-petg/15-shell.3mf](red-petg/15-shell.3mf) | antenna_tip | Olivaw Fine 0.12mm | red PETG, 0 g | 0h 02m |
| [white-pla/16-shell-1.3mf](white-pla/16-shell-1.3mf) | torso, head, fender | Olivaw Fast 0.28mm | white PLA+, 59 g | 2h 19m |
| [white-pla/17-shell-2.3mf](white-pla/17-shell-2.3mf) | fender, belly | Olivaw Fast 0.28mm | white PLA+, 11 g | 0h 38m |
| [white-pla/18-shell-pause-for-black-pla.3mf](white-pla/18-shell-pause-for-black-pla.3mf) | stencil_e01, stencil_p1 **The printer pauses at 1.2 mm: change to black PLA+, then resume.** | Olivaw Fine 0.12mm | white PLA+, 1 g | 0h 04m |
| [white-rapid-petg/19-shell.3mf](white-rapid-petg/19-shell.3mf) | 2 x arm, backpack | Olivaw Strong 0.20mm | white Rapid PETG, 81 g | 4h 16m |

## 4 options

Only for the droid voice.

| File | Parts | Preset | Plastic | Time |
| --- | --- | --- | --- | --- |
| [black-pla/20-options.3mf](black-pla/20-options.3mf) | voice_box (optional) | Olivaw Fast 0.28mm | black PLA+, 7 g | 0h 25m |

## Notes

- `fit_hub`: test piece for the wheel's D-shaped hole; not part of the robot.
- `battery_tray`: read the IMU board's hole positions first, or hold the board with double-sided tape.
- `top_plate`: measure the rocker switch first: the cut-out is 13 x 20 mm.
- `tyre`: printed 1 mm under size on purpose: it stretches over the rim.
- `visor`: measure the OLED module and its hole spacing first (24 mm assumed).
- `antenna_tip`: 4.5 mm wide: glue it on the antenna.
- `antenna`: 3 mm wide and 62 mm tall, printed standing: trim its brim.
- `voice_box`: measure the speaker and the buzzer board first. It is outside the mass model.

Made by `olivaw_print/make.py` from [print.toml](print.toml): edit that, then run `./print.sh`. To have the presets in your own OrcaSlicer: close it, then `python3 olivaw_print/orca.py install` (Python 3.11 or newer).
