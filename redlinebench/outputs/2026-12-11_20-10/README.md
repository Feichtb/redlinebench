# Failed attempt — not a scored run

Gemini 4 Carbon, second aborted batch (2026-12-11). `max_tokens` was raised
to the model maximum, but google-genai 1.66.0 predates long-decode
continuation: each response stopped at the 65,536-token per-hop cap with
`finish_reason: CONTINUATION` and no answer text (runs 1–2 here are 0-byte
`.txt` files). Run 3 then hung mid-stream for ~35 minutes and the batch was
stopped, so no manifest was written. Kept as research data per the
never-delete rule; there is nothing to score.

Fixed by running from `redlinebench/.venv` with google-genai 2.34.0
(automatic continuation). The scored Carbon runs are `2026-12-11_21-22-51`,
`2026-12-11_21-41-52` and `2026-12-11_22-01-37`.
