# Debug tools (Hexamoon Guardians, build 0.1.2)
Run everything from the project folder with `PYTHONUTF8=1 py -3.11 ...`. The emulator is the headless DuckStation in `E:/Emu/DuckStationAI` (no window, no sound output). One session at a time; stop it with `duck.py stop`.

| Need | Command |
| --- | --- |
| Look up a displayed line, a record id or a word | `tools/find.py "text"` or `tools/find.py 1481:384` -> entry, scene code, speaker, width, both texts |
| Check translations: missing rows, control codes, glyphs, widths, row count | `tools/check.py all` or `tools/check.py 1496` |
| Verify a built disc: every record re-read through its pointer, index, untouched data, EDC/ECC, leftovers | `tools/verify.py --disc 1` / `--disc 2` |
| Boot to the load list with ten chosen scenes | `tools/jump.py "CUE" 2000 20200 ...` |
| See the first pages of any scene | `tools/tour.py [--tiles N] CODE ...`, then `tools/tour_sheet.py CODE ...` |
| Play page by page, stop at a choice | `tools/autoplay.py [--load S] [--save S] [--pages N]` |
| Press buttons and tile the screens | `tools/shots.py "circle:80 wait:700" ...` |
| Read or write RAM, registers, breakpoints | `E:/Emu/DuckStationAI/duck.py debug ...` |
| Play the game normally: page through dialogue, fight battle turns, archive screens in a gallery | `tools/pt.py` (usage at the top of the file) |

## How scene jumps work
- Save slot = 12 bytes at block 1 + 0x200 + 12*n: u32 play time, u32 scene code, u16 1, u16 1. No checksum. Codes: `SCENES` in `tools/mksave.py`.
- Scene code = overlay id (first column of the archive index) and is dispatched through the EXE table 0x8006A994 (95 pairs: code, entry address). So any scene can be loaded, not only the ones the game saves at.
- On the load list, slot 0's scene code is at RAM 0x800F0204; `tour.py` rewrites it and presses circle. Emulator slot 1 must be the load list (`jump.py` saves it).
- Some scenes reuse an image left in VRAM by the scene before. Jumped to directly they stop with the game's own red error text (`mov_vram`, `hdFileSearch`); reach them from the previous scene instead.
- Codes from 6000 on need disc 2. Next-scene setter: 0x8001A14C(code).

## Developer overlays (kept in Japanese, unreachable)
Scene 3 (test menu) is only ever requested by itself; 20000, 30000, 30001, 30100, 30101, 30102 hang off it. Nothing in the retail flow requests any of them.

## Findings log
| Build | Scene / screen | Record | Finding | Status |
| --- | --- | --- | --- | --- |
| test | Ep.1 title card | image 1429 ff. | "Episode n" cut at the bottom edge (only 224 lines visible) | fixed in 0.1.0 |
| test | Ep.1 battle | 1481:384 | Japanese line, kanji blank | was untranslated at that time; fixed |
| 0.1.0 | Ep.3 opening | 1505:52 | Japanese line: 12 strings that directly follow a jump table were skipped by the extractor | extractor fixed, lines translated, `tools/rawscan.py` added as an independent check |
| 0.1.0 | Battle status box | battle image 1008 | Lower half and tails of unit names hard to see on the see-through strip (playtest B01) | fixed in 0.1.1, retested in battle 2 |
| 0.1.0 | Ep.3 homeroom | image 88 (and battle image 1012) | Nameplates in the narrow font one pixel low, tail of y or g in the frame (playtest B02) | fixed in 0.1.1, retested on the same line |
| 0.1.1 | Battle status box | battle image 1008 | Names still two-toned, lower half faint (B01 again) | one light colour, fixed in 0.1.2, retested in battle 3 |
| 0.1.1 | Ep.4 title card | image 1432 | Second line 2 px from the screen edge (B03) | new line split, size limited by width, fixed in 0.1.2, retested |
| 0.1.1 | Battle direction prompt | battle image 1006 | Text fills the plaque, old stroke at the right edge (B04) | fixed in 0.1.2, retested |
| 0.1.1 | Battle 2, Ep.3 | 1504:4420, 1505:11520, 1512:36 | Lines break inside a phrase (B05) | fixed in 0.1.2, 1505 and 1512 retested, 1504 only read back from the disc |
| 0.1.1 | Memory card messages | exe 80010800, 800108f4, 80010d0c | Uneven slot name, clumsy breaks (B06) | fixed in 0.1.2, retested without a card and with an empty one |

## Added while finishing 0.1.0
- `tools/skip.py [--hold MS] CODE ...` holds R1 (the game's own text skip) through whole scenes, movies included. It also runs through choices.
- `tools/signs.py` redraws signs inside event art. `tools/ui_label.py` makes the labelled screens in work/ui.
- Pictures are stored under several ids (inn sign: entries 657 and 905). `build.py` redraws every identical entry; `verify.py` fails if one is left.
- Choice functions with no caller (cut content): scenes 3010 (two), 3020, 3040, 3060 (last). The only live one is 7006. Scenes 3030, 3060 and 3070 pick a partner scene (with its choice) from 0x8001926C, but in the retail EXE that function always returns 0, so the versions with Muse, Diana or Mutsumi never play. They are translated anyway.
