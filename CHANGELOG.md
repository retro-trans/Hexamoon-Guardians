# Changelog

## 0.8.0 - 2026-12-29
First public release. Both disc images are the same as 0.1.2, byte for byte; only the version number is new. It includes everything listed under 0.1.0, 0.1.1 and 0.1.2, which were not released.

## 0.1.2 - 2026-12-29
Fixes from a second look at every playtest screenshot.
- Tools: the archive codec is now fully our own code, and the C helpers are compiled on first use. A clean copy of the repository rebuilds the same discs.
- Unit names in the battle status box are now one light colour. The 0.1.1 fix left their lower half tan and brown (B01).
- Episode 4 title is split as "Do or Die! Steel Demon / Battle Formation" and clear of both screen edges. The second line used to start 2 px from the left edge (B03).
- "Pick a direction!" has a margin inside its plaque, and a leftover stroke of the old lettering is gone (B04).
- Three speeches no longer break in the middle of a phrase: the second Rescue in battle 2, Diana after homeroom, and the welcome party (B05).
- Memory card messages: the slot is always called "MEMORY CARD slot 1", and lines break at natural points (B06).
- Changed files: battle images 1006 and 1008, image 1432, scripts 1504, 1505 and 1512, five lines in the program file. Sizes and palettes stay within the original limits, so nothing new for real hardware. Saves from 0.1.0 and 0.1.1 load.

## 0.1.1 - 2026-12-29
Fixes from the first playtest in normal play (tested areas: `docs/coverage.md`).
- Unit names in the battle status box are brighter. The box is see-through in battle, so the dark lower half and the tails of g, y and p disappeared (B01).
- Nameplates Schoolboy, Schoolgirl and Tyndareus sit one pixel higher. The tail of the y or g ran into the frame (B02).
- Changed files: the battle name sheet (battle image 1008) and the nameplate sheet (image 88 and its battle copy 1012). Same size and palette, so nothing new for real hardware. Saves from 0.1.0 load.
- Tools: `tools/pt.py` plays the game with ordinary inputs, archives screens and lists battle units.

## 0.1.0 - 2026-12-29
First complete English build, both discs.
- All 16,426 script records translated (scenes, choices, battle dialogue, demo script) and 122 system records (memory card, saving and loading, options, battle quotes, disc swap).
- Proportional font for all text: 304 px dialogue window, automatic wrapping by pixel width, em dash added.
- Redrawn graphics: ten episode titles, 88 name plates, date cards, calendars, chalkboards, the vow card, stand-in cards, battle commands, attack and unit names, staff roll.
- Redrawn signs inside event art (23 pictures, 32 places in the archive): school plaque, welcome party chalkboard, shopping arcade arch, inn sign and curtains, bath doors, TV caption, farewell note, changing room sign.
- Reviewed in three passes: accuracy, editorial, proofreading; glossary, spelling and house-style checks by script.
- Files outside the script region, EXE text, font and listed graphics are unchanged. No file grows; EDC/ECC regenerated for every changed sector.

Notes for real hardware
- Not tested on a console. The patch adds no RAM use beyond the original limits: overlays stay within the 35-sector load buffer, and the text routine lives in the space freed by the old strings.
- Archive entries 1429-1566 moved inside their own region, so their disc positions differ from the original. The game always looks them up through the index.
- The save file name and layout are unchanged, so Japanese and English saves should be interchangeable (not tested).
