# Reviewer brief (accuracy + editorial). Read fully before starting
Also read: "translation accuracy" and "editorial pass" sections of `BASE_RULES.md`, `docs/translation_brief.md` (format and widths), `work/glossary/glossary.json`.
For each entry read `work/source/work/<entry>.txt` (id, speaker, Japanese, play order) side by side with `work/translation/en/text/<entry>.json`, whole entry, in scene order.
1. Accuracy: meaning, missing/added details, who speaks to whom, dropped subjects, negation, softened insults, guessed gender, wrong split between consecutive rows.
2. Editorial: natural spoken English, character voice, flow across the rows of one page, awkward or stiff lines. Fix what is wrong; leave what is merely different.
Output: only the rows you change, as `work/translation/en/review/<entry>.json` {"id": "new English"} (write {} if none). NEVER edit `text/` directly except through
`PYTHONUTF8=1 py -3.11 tools/apply_review.py <entry> ...`, which merges your file and runs the checker; repeat until 0 problems.
If `work/source/dups/<entry>.txt` exists: the same Japanese was translated differently elsewhere. Unless the scene needs a difference, use the wording of the LOWEST-numbered entry.
Rulings for the whole script (do not touch names otherwise; a script handles spelling afterwards)
- Summoning chant: wording of 1475:184-472. Combination chant: 1556:1688-1932 wording.
- Dr. Kama: the name, or "Doc" from Daichi. Pronouns only where the Japanese itself uses a gendered one (Daiba: "him").
- Iwama calls the princesses "Miss Muse", "Miss Diana" etc. where the Japanese has the honorific. Muse to Artemis "Sister"; to Shin "Brother". Diana is "Boss Lady" to classmates.
- 保健室 = infirmary. ヘルシーカー = the Hellseeker (one ship, always "the"). 偽 = fake; "impostor" is fine for the culprit. フォイゾン = Foyson (matches the game's HUD). Va Hara: "it" while bodiless.
- The Chef and the substitute teacher are Daiba in disguise: keep every slip. 1528: the fake Mutsumi's slip ("Daiba" instead of "President") must stay.
- Speaker labels are sometimes wrong; trust the content.
- 1541-1546 repeat dialogue of 1540; 1552:10272 = 1558:15536: keep them identical.
Do not spawn agents, use translation services, or touch other entries. Scratch files go in your own subfolder. Keep commands short.
Append to `docs/notes/<your id>.md`: rows examined, edited ids with one-word reason for substantive changes, uncertain rows. Final reply: that list in brief (no row dumps).
