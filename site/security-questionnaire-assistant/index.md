---
title: "Security questionnaire assistant for SaaS | Jeiperd"
description: "Case study: drafts SIG-Lite and CAIQ-style answers from your policies, cites each source and routes gaps to the owner. Try the approval demo."
url: "https://pp12-cuestionarios-seguridad.vercel.app/security-questionnaire-assistant/"
lang: "en"
updated: "2026-12-04"
---

## Measured results

Ground truth was written by hand before the retriever existed (datos/etiquetas.txt). The SIG-Lite-style questionnaire was used to tune thresholds; the CAIQ-style one is the control set and was run once at the end.

| Measure | SIG-Lite-style · 150 (tuning) | CAIQ-style · 50 (control) | Total · 200 |
| Coverage: proposals with a citation | 87.3% | 82.0% | 86.0% |
| Proposals citing the right paragraph | 87.0% | 85.4% | 86.6% |
| Questions answered with registered evidence | 79.3% | 76.0% | 78.5% |
| Sent to human review | 49.3% | 46.0% | 48.5% |
| Yes / Partial / No matches the truth | 85.2% | 81.6% | 84.3% |
| “Yes” without citation or evidence | 0 | 0 | 0 |
| Questions with no answer in the policies that were routed to the owner | 5/10 | 2/3 | 7/13 |
| Machine time for all three files (import, retrieval, proposals, export) | 4.8 s (+ 4.7 s to load the model and build the index) |
| Human time, 150 questions: manual vs. assisted | 12.5 h → 8.1 h (−35.2%) estimate |

Human minutes are an estimate, not a measurement: 5 min per question by hand; 1 min to check a normal proposal, 4 min for a flagged one, 10 min for owner input. To be replaced with real timings from the first questionnaire.

The same 50 questions imported from PDF give identical proposals to the CSV.

## How it works

- Import: Excel, CSV or text PDF. It finds the header row and the question, answer and comment columns, whatever their order.
- Retrieve: hybrid search over 106 policy paragraphs: a local embedding model (bge-small, CPU, no API key) plus BM25 with a security glossary.
- Propose: the answer comes from the control register, not from a language model. Implemented + evidence → Yes. Partial → Partial. Planned → No. Nothing relevant → “No evidence found — requires owner input”.
- Flag: no evidence, low similarity or margin, or a negation in the source (“never”, “no”) that may flip the meaning of Yes.
- Approve: a person approves, edits or rejects each answer; every decision is logged with before and after. Approved answers go to a reusable library.
- Export: the answers are written back into the customer's own file (same sheet, same columns). Until approved, each answer says “DRAFT — pending owner approval”.

## What went wrong (and why approval is mandatory)

10 of 147 “Yes” proposals are wrong even though each one cites a real paragraph with evidence. Half were flagged; half were not. Examples:

- **SQ-099** Have you experienced a security incident affecting customer data in the past three years? It cited IR-09 (“no confirmed incidents”) and proposed Yes: the right fact, the opposite answer. Flagged by the negation check.
- **SQ-129** Do you use customer data to train machine learning models…? It cited PRV-07 (“never sold… or used to train”) and proposed Yes. Also flagged by the negation check.
- **SQ-126** Can we choose the region in which our data is hosted? It cited PRV-04 (data is stored in the US) and proposed Yes with high confidence. The true answer is No. Not flagged: only a human catches this.
- **SQ-002** How often does your leadership team formally review the state of security…? No policy covers it, but it found the policy-review paragraph and proposed Yes. 6 of 13 unanswerable questions got a plausible but unsupported citation.

## About SIG and CAIQ

Neither questionnaire is reproduced here. The SIG is licensed by Shared Assessments and the CAIQ's terms (Cloud Security Alliance) do not allow redistributing modified copies, so all 200 questions are original, written for this project in those two styles and domains. A real customer file is imported the same way: the tool reads the columns, not a fixed question list.

## Limits

- Fictitious company, policies and evidence. Not an audit, and not a substitute for SOC 2 or ISO 27001.
- The explanation is the cited paragraph, not prose written for the question: safer, but less polished than an LLM answer. An LLM rewrite step is a pending option, still behind the same citation rule.
- Scanned PDFs are not supported (text PDFs only). A PDF cannot be filled in place, so it is exported as CSV.
- Thresholds were tuned on 150 questions written by one model and labelled by one person; the control set is small (50).

## Files

- [Input: SIG-Lite-style questionnaire (xlsx)](https://pp12-cuestionarios-seguridad.vercel.app/files/entrada/sig-lite-style-150.xlsx)
- [Input: CAIQ-style questionnaire (csv)](https://pp12-cuestionarios-seguridad.vercel.app/files/entrada/caiq-style-50.csv)
- [Input: the same in PDF](https://pp12-cuestionarios-seguridad.vercel.app/files/entrada/caiq-style-50.pdf)
- [Output: filled xlsx (draft, pending approval)](https://pp12-cuestionarios-seguridad.vercel.app/files/salida/sig-lite-style-150.respondido.xlsx)
- [Output: filled csv (draft)](https://pp12-cuestionarios-seguridad.vercel.app/files/salida/caiq-style-50.respondido.csv)
- [Output: from the PDF, as csv](https://pp12-cuestionarios-seguridad.vercel.app/files/salida/caiq-style-50-from-pdf.respondido.csv)
- [All measurements (json)](https://pp12-cuestionarios-seguridad.vercel.app/files/cifras/cuestionarios.json)
- [Evidence register (json)](https://pp12-cuestionarios-seguridad.vercel.app/files/politicas/evidencias.json)

Need this for your own questionnaire? The service, with prices: [Security questionnaires + trust page](https://n11-cuestionarios-trust-page.vercel.app/security-questionnaires/)

## Frequently asked questions

### Does the security questionnaire assistant use an LLM to write the answers?

No. The Yes / Partial / No answer comes from the control register, not from a language model, and the explanation is the cited policy paragraph. An LLM rewrite step is a pending option, still under the same citation rule.

### Which questionnaire file formats can it import and fill in?

Excel, CSV or text PDF. It finds the header row and the question, answer and comment columns in any order and writes the answers back into the customer's own file; scanned PDFs are not supported, and a PDF is exported as CSV.

### What happens when my security policies don't cover a question?

It should answer "No evidence found — requires owner input" and route it to you instead of guessing. In the test that happened for 7 of 13 unanswerable questions; the other 6 got a plausible but unsupported citation, which is why approval is mandatory.

### Can the drafted answers go to the prospect without a human review?

No. A person approves, edits or rejects each answer and every decision is logged; until approved, each answer in the exported file says "DRAFT — pending owner approval".

### Can it fill in a real SIG Lite or CAIQ questionnaire from a customer?

The 200 test questions are original, written in SIG-Lite and CAIQ styles because neither questionnaire can be reproduced here. A real customer file is imported the same way, since the tool reads the columns, not a fixed question list.

### Does this replace a SOC 2 or ISO 27001 audit?

No. It is not an audit and not a substitute for SOC 2 or ISO 27001, and this case study uses a fictitious company, policies and evidence.

### How does the assistant decide between Yes, Partial and No for each question?

From the status of the cited policy paragraph: an implemented control with registered evidence gives Yes, a partial control gives Partial and a planned one gives No. With no relevant paragraph, it answers that the owner must provide input.

### What search method does the assistant use to find the matching policy paragraph?

A hybrid search: a local embedding model (bge-small) for meaning plus BM25 keyword ranking with a security glossary. The score is the cosine similarity plus 0.3 times the normalized BM25 score.

### Do I need an OpenAI or Claude API key to run the questionnaire assistant?

No. The embedding model runs locally on the CPU and the answers come from rules over your policies, so no API key or paid model is involved.

### How long does it take to draft answers for a 150-question questionnaire?

About 3 seconds of machine time on CPU, plus roughly 5 seconds to load the model. The human review that follows takes much longer and was estimated, not measured.

### Why are some answers flagged for review even when they cite a policy?

A proposal is flagged when there is no registered evidence, when similarity or the margin over the next paragraph is low, or when the source has a negation such as never or no that may flip the meaning of Yes.

### Why doesn't the negation check simply flip Yes to No automatically?

Because flipping on its own would be another way of guessing. The check only flags the answer, and a person decides what is true.

### Can I edit a proposed answer to Yes without a policy citation?

Only with an evidence note from the owner. The approval code rejects an edited Yes that has neither a citation nor a note, and the note travels with the answer into the export.

### What gets recorded when someone approves, edits or rejects an answer?

Each decision is logged with the reviewer, the time and the before and after values of the answer, explanation, status and evidence note, so you can see who changed what.

### How does the approved-answer library reuse answers in the next questionnaire?

Approved or edited answers are saved with their citation and evidence. When a new question shares at least 80% of its words with a saved one, that answer is offered again. Rejected answers never enter.

### Can I export only the approved answers and leave the rest blank?

Yes. The export has an option that leaves unapproved answers empty; without it, they are written with the draft mark so nothing passes for final.

### What if the customer's spreadsheet has no comment column?

The export adds the answer or comment column when it is missing and leaves everything else in the customer's file untouched.

### Can it import a questionnaire sent as a Word document?

Not yet. Today it reads Excel, CSV and text PDF; Word (.docx) and OCR for scanned PDFs are on the pending list.

### What goes into the comment column next to each answer?

The explanation, which is the cited policy paragraph, then the source, the evidence IDs and titles, and the owner's note if there is one. Unapproved answers start with the draft mark.

### How should my security policies be written so the assistant can cite them?

As in the demo: short paragraphs, each with an ID, the control text, a status (Implemented, Partial, Planned or Not implemented) and the IDs of the evidence that backs it.

### What is an evidence record and why does a Yes need one?

It describes an artifact the company keeps, such as an export, screenshot or signed record, with an ID and a date. Yes is only proposed for an implemented control with registered evidence, and a test enforces zero Yes without it.

### Where does the approval demo save my decisions?

Only in your browser. The demo loads the assistant's real proposals for the 150-question SIG-Lite-style questionnaire and nothing you decide leaves the page.

### Can I filter the approval demo to see only the flagged questions?

Yes. The demo filters by all 150 questions, flagged for review, no evidence (owner input) and pending.

### What can I download from the approval demo, and can I start over?

A CSV with the customer's columns and only the approved answers, and the approved-answer library as JSON. A reset button clears your decisions in that browser.

### Can my team approve questionnaire answers together in a shared app?

Not yet. The demo is static and saves in one browser; a multi-user backend for shared approval and a shared library is pending.

### Why were rules chosen over a local language model running on CPU?

A local model on CPU would take around 30 minutes for 200 questions and can state things the policy doesn't say. With rules, zero Yes without evidence is a property of the code; the cost is a less polished explanation.

### Which embedding model does the assistant use and under what license?

BAAI/bge-small-en-v1.5 under the MIT license, run in ONNX through fastembed (Apache-2.0). The model is about 65 MB and is stored outside the repository.

### How do I run the questionnaire assistant on my own computer?

Create a Python virtual environment, install requirements.txt, then run the scripts that build the inputs and answer the questionnaires; the README lists each command, including the tests.

### Why does keyword search alone miss so many questionnaire questions?

Because customers phrase questions with other words than your policies. In testing, BM25 alone reached 54% coverage, embeddings alone 79% top-1 accuracy, and the hybrid 87%.

### How was the threshold for answering no evidence found chosen?

A proposal needs similarity of at least 0.65 and lexical coverage of at least 0.10. The values were picked on the tuning set to keep precision at 85% or more with the widest coverage.

### How many proposals came out with low confidence and what happens to them?

In the 150-question run, 54 were high, 60 medium and 36 low confidence. Every low-confidence proposal goes to human review.

### What should I check first when reviewing the drafted answers?

Start with the owner-input and flagged answers, then look closely at Yes answers to questions about customer choices, frequencies or figures, which are the errors the checks still miss.

### Which kinds of questions does it still get wrong without flagging them?

Mostly questions like Can we choose, How often or How many, where the cited paragraph is on topic but doesn't answer the specific point. 5 of the 10 wrong Yes answers went unflagged.

### How can I hire someone to answer my security questionnaire with this assistant?

The case study links to the service page Security questionnaires + trust page, which lists the prices. You can also write by email or WhatsApp from the page footer.

### Does the assistant send my policies or the customer's questionnaire to an external API?

No. Search and answers run locally without any API, and the online demo keeps your decisions in your own browser.

### What does the library store for each approved answer?

The question, answer, explanation, citations, cited text, evidence and owner note, plus who approved it and when.

### What happens to an answer after I reject it?

It is discarded: a rejected answer goes neither into the library nor into the exported file, where its cells stay empty.

### How do automated tests keep the questionnaire assistant honest?

A test fails if any Yes lacks a citation or evidence, and others cover import, approval and export; the tests run without the model using BM25 and pass in GitHub Actions.

### What if the questionnaire has a title or instructions above the header row?

The importer looks for the header row instead of assuming it is the first one, then maps the question, answer and comment columns from there.

### Can the assistant process several questionnaires in one run?

Yes. In the case it processed three files, an xlsx, a csv and a pdf, in 4.8 seconds of machine time plus 4.7 seconds to load the model and build the index.

### What is BM25, and why combine it with an embedding model?

BM25 ranks paragraphs by shared keywords, weighting rare words more. Embeddings match meaning even when the words differ. Together they catch both exact security terms and rephrased questions.

### What is the security glossary in the keyword search for?

It maps synonyms, so a question that says one term can still match a policy paragraph that uses another word for the same control.

### Can I see the exact policy text behind an answer before approving it?

Yes. Each proposal shows the cited paragraph text and the linked evidence records, so the reviewer judges the source, not just the Yes or No.

### What hardware do I need to run the questionnaire assistant?

An ordinary computer: it runs on CPU only, with no GPU, and the embedding model is about 65 MB.

### Is the approval logic in the web demo the same as in the Python tool?

Yes. The rules live in Python and in JavaScript, and a test compares both so the demo behaves like the tool.

### How do I answer a question the policies missed and keep the proof?

Edit the answer and add an evidence note describing what backs it; the note is saved in the library and printed in the exported comment as the owner's note.

### What does the assistant need from my company to work on a real questionnaire?

Your security policies with a status per control, an evidence register, the customer's questionnaire file, and an owner who reviews and approves every answer.

### What is the difference between flagged for review and owner input?

Flagged means there is a proposed answer that needs a closer look. Owner input means the assistant found no paragraph strong enough and leaves the answer to you.

### How does it handle a question asking whether customer data trains AI models?

In the test it cited the paragraph saying data is never sold or used to train and still proposed Yes, so the negation check flagged it for a person to set the answer.

### Why does confidence drop when two policy paragraphs score almost the same?

A small margin between the best and second-best paragraph means the match is ambiguous. High confidence requires a clear lead, so close calls end up as medium or low and are easier to spot.
