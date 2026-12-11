# Failed attempt — not a scored run

Gemini 4 Carbon, run 1 of an aborted 3-run batch (2026-12-11). With no
`max_tokens` set, the 65,536-token default output cap covered thinking and
answer together: the model spent all of it thinking and returned
`finish_reason: MAX_TOKENS` with an empty answer (`gemini-4-carbon_run01.txt`
is 0 bytes). The batch was stopped before runs 2–3, so no manifest was
written. Kept as research data per the never-delete rule; there is nothing
to score.

The scored Carbon runs are `2026-12-11_21-22-51`, `2026-12-11_21-41-52` and
`2026-12-11_22-01-37`.
