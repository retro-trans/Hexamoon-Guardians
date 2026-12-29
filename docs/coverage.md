# Coverage - version 0.8.0 (same discs as test build 0.1.2)

## Translation
| Source | Records | Translated | Kept |
| --- | --- | --- | --- |
| Scene overlays (dialogue, narration, choices, developer stubs inside scenes) | 15,633 | 15,633 | 0 |
| Battle overlays (battle dialogue) | 674 | 674 | 0 |
| Demo script (scene 80000, not reachable in the retail flow) | 119 | 119 | 0 |
| Executable (memory card, save/load, options, disc swap, battle quotes) | 237 | 122 | 115 debug labels, digits and templates |
| Graphics made of text (titles, dates, name plates, boards, cards, credits, battle sheets) | 40 entries, 34 credit cards, 4 battle sheets | all | 0 |
| Signs inside event art | 36 pictures with readable Japanese | 23 (32 archive places) | 13, see below |
| Movies | 61 different | no text to translate | one calligraphy flash, kept as art |

Deliberately kept in Japanese:
- Seven developer test overlays (scenes 3, 20000, 30000, 30001, 30100, 30101, 30102) and one dead duplicate (2004). The scene-change trace shows nothing in the game leads to them.
- Developer error messages in the executable (never shown in normal play).
- Trade show demo cards 443, 855, 859 (used only by the demo script).
- Small kana line in the title logo; ON/OFF full-width letters.
- Signs kept as art: calligraphy scrolls (647, 939), a notice cut off by the picture edge (295), one kana on a costume (712, 717, 722, 730), an upside-down bandage label (1108), part of a thought bubble (391). Full list in docs/notes/image_text.md.
- Voices.

Checks: `check.py all` 0 problems; `verify.py` PASS on both discs (every record re-read through its own pointer); `rawscan.py` 0 leftovers, independent of the extractor.

## Playtest (DuckStation, headless, normal boot; scenes started from edited memory card data unless noted)
| Area | Seen in the game | Not covered |
| --- | --- | --- |
| Start-up and menus | boot, opening movie, title, options, load list, save list, saving, overwriting, fresh boot and load, no-memory-card messages, insert-disc prompts of both discs | card errors other than a missing card |
| Story scenes | Episodes 1-3 read page by page in normal play; elsewhere the first pages of every scene on both discs; Episode 7 (from 7020) run with the text skip to its save prompt | most lines of Episodes 4 and later were checked by tool only (width, line count, glyphs) |
| Choices | scene 3070: three options, highlight bar, first and second branch (partner value forced in emulator memory) | scene 7006, the only choice a player can meet. The choices in 3010-3070 never appear in the retail game: nothing calls them, or the partner value they need is always 0. Episode 3 was read in full and showed none |
| Battles | battles 1-3 cleared in normal play: move, normal and Deadly attacks, counter, heal (self and ally), rescue, status pages, battle options, attack movies off, quotes, defeat; battles 4-7 and 9-10: opening dialogue or map, command menu, attack list, status box, direction prompt | battles 4 and later past the opening; Special attacks by the player |
| Ending | epilogue, credits, final card | - |
| Disc swap | the prompt on disc 1; disc 2 booted separately and loads the same card | swapping during play |
| Hardware | - | never run on a console |

Scenes 2010, 3071, 3080, 5011-5016, 6020, 7001-7006, 8010 and 22000 stop with a developer error when started directly. For all but 5011, 5013 and 5015 (same family, not repeated) the original Japanese discs were tested and stop the same way: these scenes need pictures left by the scene before. 2010, 3071 and 3080 work when reached in order.
