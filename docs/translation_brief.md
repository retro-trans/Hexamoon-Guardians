# Translator brief (read fully before starting)
Game: Hexamoon Guardians, a 2000 PS1 anime school/robot adventure, fully voiced. Target: natural spoken English.
Read `BASE_RULES.md` ("When translating dialogue", "any kind of text") and `work/glossary/glossary.json` first. Names in the glossary are locked.

**Input** `work/source/work/<entry>.txt`: `id<TAB>speaker<TAB>japanese`, play order. `--` page break, `==` scene/branch label.
`=id` = the same string shown again (already has a row): do not output it twice, but pick wording that fits every use.
`speaker*` = not a plain dialogue print (choice/caption/other). Speaker labels: `LittleGirl` is the plate "Girl".
**Output** `work/translation/en/text/<entry>.json`: one JSON object `{"id": "English", ...}`, every id exactly once, UTF-8.

Rules
- One row = one on-screen line. A page (rows between `--`) shows at most 3 lines. Never merge or split rows; split the English at the matching point.
- Width: max 300 px per line, about 52 characters. `@` is a line break inside a string (each part has its own limit). Battle lines with {N##T#} codes: max 230 px per part, same number of `@` or fewer.
- Copy `{...}` codes exactly, at the same place. `~`/long vowels, `……` -> `...` (three dots). Use only ASCII plus the em dash. `♪` is allowed.
- Restore dropped subjects/verbs. Do not soften insults or innuendo; do not add explanations. Do not guess gender.
- Characters call each other by first name as in Japanese; no honorifics except where a joke needs them (`先生` -> Teacher / Sir / Ms. as fits).
- Choice rows that start with two full-width spaces: start the English with 8 ASCII spaces (24 px, room for the cursor).
- Debug/placeholder rows (e.g. `ディアナ、２４－０１`) : translate literally and briefly.
- Validate with `PYTHONUTF8=1 py -3.11 tools/check.py <entry> ...` and fix everything it reports.
Report back only: entries done, rows examined vs rows in file, new names/terms you had to coin (JP -> EN), unsure rows (id + reason). No row dumps.
