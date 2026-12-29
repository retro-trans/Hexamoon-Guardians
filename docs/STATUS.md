# Status - version 0.8.0 (2026-12-29)
The first public release. The discs are the same as test build 0.1.2.
Done: extraction, font, translation, accuracy + editorial + proofreading passes, graphics, both discs built and verified. Playtest: Episodes 1-3 and their battles cleared in normal play. Coverage: docs/coverage.md.

## Rebuild from scratch
1. Original discs in the project folder (`Hexamoon Guardians (Japan) (Disc n).bin`), 64-bit Python 3.11 with Pillow, numpy and keystone-engine, and gcc on the PATH. Commands: README.md, "Translate it".
2. `tools/iso.py` (extract files to work/source), `tools/extract.py`, `tools/extract_exe.py` (Japanese records, local only), `tools/worklist.py` (reading sheets).
3. Fresh clone only: `tools/strip_jp.py --restore`.
4. `tools/images.py`, `tools/signs.py`, `tools/battle_ui.py`, `tools/staffroll.py` (graphics into work/translation/en/images).
5. `tools/check.py all`, `tools/build.py`, `tools/verify.py --disc 1`, `tools/verify.py --disc 2`, `tools/make_patch.py`.

## Editing text
Edit `work/translation/en/text/<entry>.json`, then check, build, verify. Limits: dialogue 3 lines of 304 px, battle lines 230 px, save-slot names 11 characters, choice rows start with 8 spaces.

## Open points
- Never run on real hardware.
- Small Japanese logo text above HEXAMOON on the title screen and a calligraphy flash in one battle movie are kept as art.
- Voice is Japanese and has no subtitles outside the dialogue windows; the movies have none in the original either.
- Rows the translators could not settle from text alone are listed under "uncertain" in docs/notes/R01-R12.md.
