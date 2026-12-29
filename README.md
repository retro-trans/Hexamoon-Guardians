# Hexamoon Guardians — translation project

An English translation of **Hexamoon Guardians** (PlayStation, Increment P, 2000), and the tools it is built with.
It supports the original two-disc Japanese release, **SLPS-02641** and **SLPS-02642**.

## Contribute

The whole script is translated, but no human has proofread it yet, and only Episodes 1 to 3 have been played through in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

**[Download v0.8.0](https://github.com/retro-trans/Hexamoon-Guardians/releases/tag/v0.8.0)**, the first public release. It covers:

- All dialogue, narration, choices and battle lines: 16,426 script entries.
- All 122 messages the player sees from the program: saving, options, memory card, disc change and battle quotes.
- Text in pictures: episode titles, name plates, dates, battle menus, the staff roll, and signs in the artwork.
- A proportional English font.

The voices stay in Japanese. A few pieces of writing are kept as art, such as the small line above the title logo.
[docs/coverage.md](docs/coverage.md) lists them.

### Apply

The game has two discs, and each one needs its own patch.

**The easy way:** in [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), select **Automatic**, refresh the catalog
and choose the `.bin` of your own Japanese disc 1. Choose **Latest**, **Original format** and a new output file. Then do the same with disc 2.

**By hand:** use the patch for each disc.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation | Disc 1 (SLPS-02641) | Japanese disc as one raw `.bin` (2352 bytes per sector) | `Hexamoon-Guardians-English-v0.8.0-Disc1.xdelta` |
| PlayStation | Disc 2 (SLPS-02642) | Japanese disc as one raw `.bin` (2352 bytes per sector) | `Hexamoon-Guardians-English-v0.8.0-Disc2.xdelta` |

Your `.bin` files must match these values. The patch refuses a disc that does not.

| | Disc 1 | Disc 2 |
| --- | --- | --- |
| Size | 682,675,056 bytes | 714,445,872 bytes |
| Japanese SHA-1 | `fd970c8b15fa2d19b5d32833c6fe1c2cd2e5aa9f` | `d2a924d99c9c4faf201f8e2bb445ba92564945ae` |
| Patched SHA-1 | `35d16ca310d8729a75b6453f45929d1145325d1c` | `63bad062d2ff8448b3a6e82636c39c2b5fc7c77e` |

Use Delta Patcher, or xdelta3 on the command line. Do the same for disc 2:

    xdelta3 -d -s "Hexamoon Guardians (Japan) (Disc 1).bin" Hexamoon-Guardians-English-v0.8.0-Disc1.xdelta "Hexamoon Guardians (English) (Disc 1).bin"

Copy each original `.cue` and change the file name inside it to the new `.bin`.

**Start the patched game from a cold boot and load a memory card save.** Emulator save states from the Japanese discs or from an older
build keep old data in memory. The save format is unchanged, but saves made with the Japanese version have not been tested.

## Check the translation

With your own discs extracted (the first steps [below](#translate-it)), this shows a line in English and Japanese, with its scene, speaker and width:

```sh
py -3.11 tools/find.py "Even Dolgaiar"   # search either language
py -3.11 tools/find.py 1504:4420         # one entry
```

The English is stored by position on the disc. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translation_brief.md](docs/translation_brief.md)**.

Put both `Hexamoon Guardians (Japan) (Disc n).bin` files in this folder, then:

```sh
# 1. extract the discs and the text
py -3.11 tools/iso.py "Hexamoon Guardians (Japan) (Disc 1).bin" work/source/disc1
py -3.11 tools/iso.py "Hexamoon Guardians (Japan) (Disc 2).bin" work/source/disc2
py -3.11 tools/extract.py
py -3.11 tools/extract_exe.py
py -3.11 tools/worklist.py               # reading sheets in work/source/work
py -3.11 tools/strip_jp.py --restore     # working copies in work/translation/en/text

# 2. edit work/translation/en/text/<entry>.json, then check every line
py -3.11 tools/check.py all

# 3. draw the English pictures, build both discs, read them back
py -3.11 tools/images.py
py -3.11 tools/signs.py
py -3.11 tools/battle_ui.py
py -3.11 tools/staffroll.py
py -3.11 tools/build.py
py -3.11 tools/verify.py --disc 1
py -3.11 tools/verify.py --disc 2

# 4. make the patches, and update the English copies in this repository
py -3.11 tools/make_patch.py 0.8.0 path/to/xdelta3.exe
py -3.11 tools/strip_jp.py
```

Without any changes this rebuilds the exact 0.8.0 discs above. The finished discs and patches are in `work/output`.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translation_brief.md](docs/translation_brief.md) | **start here**: rules for editing lines, widths and codes |
| [docs/STATUS.md](docs/STATUS.md) | current state, limits and open points |
| [docs/coverage.md](docs/coverage.md) | what is translated, what is kept, what has been tested |
| [docs/debug_tools.md](docs/debug_tools.md) | the tools for finding lines and testing scenes, and the bugs found so far |
| [docs/engine_notes.md](docs/engine_notes.md) | how the archive, scripts, font and pictures work |
| [docs/notes/](docs/notes) | translation and review notes, with the lines still in doubt |
| [tools/](tools) | extraction, build, checking, patch and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Windows, 64-bit Python 3.11 and `gcc` on the PATH (for example from MinGW-w64):

```sh
pip install numpy pillow keystone-engine
```

Two small C helpers are compiled the first time they are needed. Only the code listing in `tools/xref.py` also needs `capstone`. The lettering uses fonts that come with Windows. In a Windows console, set
`PYTHONUTF8=1` first.

The tools only read the original discs. The patched copies go to `work/output`. The playtest tools (`pt.py`, `jump.py`, `tour.py`, `skip.py`,
`shots.py`, `autoplay.py`) also need a local DuckStation controller, and its path is written in each file. You do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by its original makers. This repository has no disc image and no Japanese script. You need
your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools, reverse engineering and testing were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

No official English names were found, so names follow the myths they are taken from.

## Status

| | |
| --- | --- |
| Translation | 16,426 of 16,426 script entries, 122 program messages, and the text in pictures apart from the pieces kept as art |
| Human proofreading | not started. The script has had three machine passes: accuracy, editing, proofreading |
| Playtesting | partial, in DuckStation only |

**Played in English:** Episodes 1 to 3 with their battles, saving and loading, and the options, on test builds 0.1.0 and 0.1.1. The later changes
were checked in the game, except one line in battle 2. The opening pages of nearly every other scene, and the ending with its credits, were
seen by jumping to them.

**Not played yet:** Episode 4 onward from start to finish, changing discs during play, the choice in Episode 7, memory card errors other than a
missing or empty card, and anything on a real console.

[CHANGELOG.md](CHANGELOG.md) lists every version.
