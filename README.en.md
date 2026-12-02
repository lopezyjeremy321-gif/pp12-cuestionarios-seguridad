# PP12 · Security questionnaire assistant (SIG-Lite-style / CAIQ-style) + trust page

**Who it's for:** the founder of a 9-person logistics SaaS whose Fortune 1000 prospect sent a 200-question security questionnaire, and who doesn't have SOC 2 yet.

The assistant reads the policy library of "Rutas Logísticas SaaS (demo)" (a fictitious company) and proposes, for each question, **Yes / Partial / No with the exact policy, paragraph and evidence**. Anything it cannot back up is marked **"No evidence found — requires owner input"** instead of being made up. Every answer goes through human approval (approve, edit or reject, with history), and the questionnaire is exported **in its original format** (same Excel sheet or same CSV).

Case study: https://pp12-cuestionarios-seguridad.vercel.app/ · Approval demo: https://pp12-cuestionarios-seguridad.vercel.app/demo/ · Example trust page: https://pp12-cuestionarios-seguridad.vercel.app/trust/

> **100% fictitious data.** Not an audit and not a substitute for SOC 2 or ISO 27001. No SIG or CAIQ question is reproduced: all 200 are original.

## Measured results
Ground truth was labelled by hand before the retriever existed. Thresholds were tuned on the SIG-Lite-style set only; the CAIQ-style set is the control and was run once.

| Measure | SIG-Lite-style · 150 (tuning) | CAIQ-style · 50 (control) | Total · 200 |
|---|---|---|---|
| Coverage (proposals with a citation) | 87.3% | 82.0% | **86.0%** |
| Proposals citing the right paragraph | 87.0% | 85.4% | **86.6%** (target ≥ 80%) |
| Answered with registered evidence | 79.3% | 76.0% | 78.5% |
| Sent to human review | 49.3% | 46.0% | 48.5% |
| Yes / Partial / No matches the truth | 85.2% | 81.6% | 84.3% |
| "Yes" without citation or evidence | 0 | 0 | **0** (enforced by a test) |

- Machine time: ~3 s for 150 questions (+ ~5 s to load the model), CPU only, no API.
- Estimated human time for 150 questions: 12.5 h manual → 8.1 h assisted (−35%). These minutes are assumptions, not measurements.
- 10 of 147 "Yes" proposals are wrong even though they cite a real paragraph with evidence (e.g. "Have you had an incident?" → cites "no confirmed incidents" and proposes Yes). The negation check flagged 5 of them; the rest only a human catches. That is why nothing is exported without approval.
- Site: axe 0 violations, mobile without horizontal scroll, the demo exercised in a real browser, 19 tests passing.

## Run it
```
uv venv .venv && uv pip install -r requirements.txt
python scripts/crear_entradas.py
python scripts/responder_cuestionarios.py
python scripts/build_site.py && python scripts/verify_site.py
python -m unittest discover -s tests -t .
```

Author: Jeremy López · Jeiperd Solutions · Español: [README.md](README.md) · MIT license
