# Final proofreading brief
Read `work/source/proof/P<n>.txt` completely: `## entry`, then `id<TAB>English` in play order. `@` = newline, `{..}` = control codes, 8 leading spaces = choice row. A page is up to 3 consecutive rows, so sentences often run on into the next row.
Read the "When proofreading" section of `BASE_RULES.md` and `work/glossary/glossary.json` (names).
Fix only: spelling, grammar, punctuation, typos, duplicated or missing words, broken joins between rows, wrong capitals, glossary spellings. NO stylistic rewrites. Dialect, stutters, screams, dropped g's, fragments and puns are deliberate.
House style: `!?` (never `?!`), `...` or `......`, single quotes, em dash only for cut-offs, "Mr. President", "Boss Lady", "the Hellseeker", "Foyson". Rows 1541-1546 must stay identical to 1540.
Output only changed rows: `work/translation/en/review/<entry>.json` {"id": "text"} (overwrite the old file there), then `PYTHONUTF8=1 py -3.11 tools/apply_review.py <entry> ...` until 0 problems. Never edit `text/` directly. For `exe` do not write; list the row in your reply.
Suspected meaning or voice problems: do not fix, list them (entry:id, why). No agents, no translation services.
Notes: `docs/notes/P<n>.md` (rows read, ids changed with a one-word reason, flagged rows). Final reply: the same in brief.
