# Hexamoon Guardians (PS1, SLPS-02641/02642) - engine notes

Run Python tools with 64-bit `py -3.11` (set PYTHONUTF8=1). Everything in `work/source/` is local only.

## Discs
| Disc | SHA-1 | Sectors |
|---|---|---|
| 1 | fd970c8b15fa2d19b5d32833c6fe1c2cd2e5aa9f | 290253 |
| 2 | d2a924d99c9c4faf201f8e2bb445ba92564945ae | 303761 |

`SLPS_026.41/.42` (LBA 24) and `HEXAMOON.BIN` (LBA 225, 81759 sectors) are byte-identical on both discs, so one
patch serves both. HEXAMOON.XA follows directly, so HEXAMOON.BIN cannot grow: repack overlays inside category 1.

## HEXAMOON.BIN (`tools/hexbin.py`)
7 x u32 category start indices (0,1471,1567,1568,1830,3577,3585) then 3585 x (id, sector, bytes). No gaps.
RAM copy of the index: 0x80085c78 (read once). Loader `0x8001cc88(cat,id,dest,flag)`; raw or `9D 89 'ike'` LZ
(`0x8001b724`; our own codec is `tools/ikec.c`, used through `tools/ike.py`). Uncompressed data is accepted anywhere the loader is used.
- cat 0 images (TIM), cat 1 = 96 MIPS overlays (entries 1471-1566, sectors 23121-24104), cat 3/4/5 containers:
  (count<<16,0) then (id,offset)*(count-1).

## Overlays
Load at 0x800DE480. Hard ceiling 0x800F0000 (font load buffer) = 72576 bytes; largest is 63884.
First word = overlay number, then string pool, then -O0 code. Strings referenced by lui/addiu pairs, NUL terminated,
4-byte aligned. `tools/extract.py` -> `work/source/script/<entry>.json` (strings, refs, events in play order).
Entry 1493 (id 2004) is a dead older build of 2000 (own base); 1492/1555 (30101/30102) and 1474/1480/1484/1491 are debug tests.
Script API: print 0x8001a2a0(str) (each print = one line), wait text 0x8002ea24, wait button 0x80048d14,
voice 0x8001a1c0(id), box T0/T1/T2 0x80048e50(n), speaker funcs 0x80048ee8..0x80049978 (each prints an N## string at 0x80073504..).

## Text engine
Parser 0x8002e19c -> ring of 256 x 12-byte records at 0x800c68e8 (+0 code, +4 delay|0x80=line end, +5 type, +6 window,
+7 active, +8 RGB). Indices gp(0x80073308)+0x180 write, +0x181 temp, +0x182 read. Bytes >=0x80 = 2-byte SJIS.
ASCII = control: `R/G/Bxx` colour, `!n` speed, `*` speed 0, `@` newline, `;`, ` ` type 3, `Cn` string var (2-byte codes,
set by 0x8002e72c), `%<+|-|Z>n` + `Hn` number (fullwidth digits, 0x8002dd58), `^nn` min width, `Nnn` nameplate, `Tn` box, `Ennnnn` wait.
Unknown ASCII -> error screen 0x8001c10c.
Layout 0x8002d534: glyph uv from 0x8002d2d0 (binary search in sorted SJIS table 0x800119c0, 1752 entries, 0xFFFF end, count at gp+0x358),
sprites 0x14 bytes at 0x800c54d8; advance is `addiu v0,a0,0xc` at 0x8002d7cc (+letter spacing at 0x8007afe0+0xc). Line step 12+0xe(ctx).
Font: cat 0 entry 89 (id 0), raw 4bpp TIM 256x256, VRAM (0x3c0,0x100); each of the 4 bitplanes is a page of 21x21 12px cells,
plane chosen by CLUT 0x7f3c + 64*plane. Kanji part of the table (index ~240 on) can be reclaimed for code/data.
Dialogue window: 304px wide, 3 lines.

## Image text to translate
- Nameplates: entry 88 (id 9800) and cat3 *.1012, 4x13 plates of 64x16 from y=48, N## = index (N51 = ???).
- Battle UI: cat3 *.1006 (commands), .1007 (attack names, 2 cols of 128x12), .1008 (unit names, 96x12). 15 copies each, identical.
- Episode titles: entries 1429-1438. Dates: 235-238,240,264,289,305,313. Calendars 380,1375,1377,1378. Vow 90. Chalkboards 381,383.
- Staff roll: entry 3579, items 1-38.
- Placeholder cards (check for use): 864,891,896,909,918,1082,1083,1160-1162,1357,1359,1368. TGS demo leftovers: 443,855,859.

## Emulator
Headless DuckStation, driven by the playtest tools: see `docs/debug_tools.md`.

## 'ike' LZ (tools/ikec.c = compressor and decompressor, tools/ike.py comp/dec/dlen; output checked against the game's routine on all 11,962 blocks; verified round trip, always smaller than the original)
13-byte header (length = [11]|[12]<<8|([10]>>2)<<16), then LSB-first 16-bit flag words interleaved with bytes.

## Image rebuild recipe
- `tools/tim4.py` loads/saves TIM indices. Nameplates (entry 88 + item 1012 in 15 cat 3 containers): plate = 64x16 at (64*(n%4), 48+16*(n//4)),
  text fill index 15, outline 2; clean background = most common index over all 52 plates, ignoring 2 and 15.
- Title cards 1429-1438 are 320x240 8bpp (512-byte CLUT). Clean background = per-pixel median over the 10 cards.
- Raw or compressed data must fit the entry's original sector count (build.py checks). Nested items must fit their slot in the container.
- `build.py` reads `work/translation/en/images/<entry>.bin` as the full replacement entry.

## Build and text notes (read with docs/STATUS.md)
- All 16,426 script rows and 122 exe strings drafted. EXE small-data strings 0x80073374-0x80073410 (Yes/No, chapter save names) are in exe.json too. The other 115 exe strings are debug names (retained).
- Save slot names: strcpy into a 24-byte stack buffer at offset 12 -> max 11 one-byte characters. Save title 0x8001068c: fixed 28-byte copy, must stay full-width.
- build.py packs entries 1429-1566 as one region (title cards shrank, overlays grew) and patches nested items: images/battle.<item>.tim (15 containers), images/3579.<item>.tim.
- Image builders: tools/signs.py (signs in event art, keeps each palette), tools/images.py (titles dates plates vow calendars boards cards), tools/battle_ui.py, tools/staffroll.py. Previews in work/ui/images.
- STR movies: 61 unique, sampled 1 frame/s: no subtitles; only a calligraphy flash (zetsu) in BTL2/MOV00021 (kept as art). TGS'99 demo cards 443/855/859 kept (demo script only).
- Emulator helper: tools/shots.py. Title menu: circle confirms, then about 5 s of loading. No-save message screen verified in game.
- Full-screen cards: only the top 224 lines are visible; keep text above y=215.
- Text is final: accuracy + editorial (R01-R12), proofreading (P1-P4), then tools/style_pass.py --write. Later edits: edit text/, run check.py all, rebuild.
- Test chapters: tools/jump.py CUE CODE... boots to the load list (codes in tools/mksave.py).

## Battle unit table
0x800736C0, 32 bytes per unit: s16 x at +4, y at +6, health at +20, last damage at +22, destroyed flag at +28. Unit 0 Dolgaiar, 1 Zagreus, enemies after that (`tools/pt.py units`).

## State of 0.1.2
Finished: both discs built, verified and patched. Coverage and untested areas: docs/coverage.md. Rebuild steps: docs/STATUS.md.
