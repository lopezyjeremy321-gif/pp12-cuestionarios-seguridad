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

### What is a SIG Lite style security questionnaire?

A SIG Lite style questionnaire follows the lighter version of the Standardized Information Gathering questionnaire from Shared Assessments, used to review a vendor's security by domain. The 150 questions in this case are original and written in that style; none is copied.

### What is the CAIQ and who publishes it?

The CAIQ (Consensus Assessments Initiative Questionnaire) is published by the Cloud Security Alliance and asks cloud providers about controls tied to its Cloud Controls Matrix. This case uses 50 original CAIQ-style questions, not the real ones.

### Why doesn't the case study include real SIG or CAIQ questions?

Because of licensing: the SIG is licensed through Shared Assessments and the CAIQ terms do not allow redistributing modified copies. The conservative choice was to write all 200 questions from scratch in those styles and domains.

### How accurate were the policy citations in the 200-question test?

86.6% of the proposals cited the right policy paragraph, above the 80% target, measured against a ground truth labelled by hand before the retriever existed.

### What share of the 200 test questions got an answer with a citation?

86.0% overall: 87.3% of the 150 SIG-Lite-style questions and 82.0% of the 50 CAIQ-style ones. The rest went to the owner as questions without enough support.

### How often did the proposed Yes / Partial / No match the correct answer?

84.3% of the time across both questionnaires: 85.2% on the SIG-Lite-style tuning set and 81.6% on the CAIQ-style control set.

### How was the ground truth for the questionnaire test written?

By hand, before the search engine was built, allowing more than one acceptable answer (for example Yes or Partial) and NA for questions that don't apply. Its limit: the same person labelled the truth and built the system.

### Why were thresholds tuned on one questionnaire and tested on the other?

So the headline numbers aren't fitted to the answers. The 150 SIG-Lite-style questions were used for tuning, and the 50 CAIQ-style questions were the control set, run only once at the end.

### What percentage of answers were flagged for the owner in the test?

48.5% of the 200 answers were flagged for owner review because of missing evidence, low confidence or a negation. That figure shows where to look first; every answer still needs approval.

### How many answers in the test were backed by registered evidence?

78.5% of the 200 questions were answered with a registered evidence record behind them (79.3% SIG-Lite-style, 76.0% CAIQ-style).

### How many Yes answers were wrong even though they cited a real policy?

10 of 147 Yes proposals were wrong while citing a real paragraph with evidence. The negation check flagged half of them; the other half only a human reviewer catches.

### Why did the assistant answer Yes to a question about past security incidents?

It cited the paragraph saying there were no confirmed incidents and proposed Yes: the right fact with the opposite answer. The negation check flagged it for review.

### Why did it say Yes to letting the customer choose the data hosting region?

It cited the paragraph stating data is stored in the US and proposed Yes with high confidence, when the true answer is No. Nothing flagged it, which is why a person reviews every answer.

### What happened with the question about how often leadership reviews security?

No policy covers it, but the assistant found the policy-review paragraph and proposed Yes. It is an example of a plausible citation that does not actually answer the question.

### How much human time can the assistant save on a 150-question questionnaire?

An estimate, not a measurement: 12.5 hours by hand versus 8.1 hours assisted (about 35% less), assuming 5 minutes per manual question and 1, 4 or 10 minutes per normal, flagged or owner-input proposal.

### Who is this security questionnaire case study written for?

For the founder of a 9-person logistics SaaS whose Fortune 1000 prospect just sent a 200-question security questionnaire, and who doesn't have SOC 2 yet.

### Can a startup without SOC 2 still answer an enterprise security questionnaire?

Yes. A questionnaire asks about your controls, so you answer with what your policies and evidence support and say Partial or No where that is the truth. The demo company has no SOC 2 and lists a readiness project on its roadmap.

### Is it better to answer Partial honestly than to say Yes to win the deal?

In general, yes: a Yes you can't back up can come back when the customer asks for evidence or writes it into the contract. That is why the assistant only proposes Yes for an implemented control with registered evidence. This is not legal advice.

### What is a trust page and what does it usually show?

A trust page, or trust center, is a public page where a company describes its security controls, subprocessors, documents available on request and a security contact. The example at /trust/ is generated from the same policies as the questionnaire answers.

### How does the example trust page decide that a control is In place?

Only when the policy says the control is implemented and there is registered evidence for it. Otherwise the control appears as In progress or Not yet.

### Why does the example trust page show controls that aren't done yet?

Because a trust page that only shows the good parts is the same temptation as an inflated questionnaire. It also publishes a roadmap: an independent penetration test, a SOC 2 readiness project and a disaster recovery exercise.

### Which subprocessors does the demo trust page list?

Amazon Web Services for hosting, database and backups; Google Workspace for email and documents; Postmark for transactional email; and Sentry for error monitoring, all in the United States. Customers get 30 days' notice before a new one. The company is fictitious.

### What security documents does the example trust page offer under NDA?

The security policy set, the incident response plan, the business continuity plan with RPO and RTO, an architecture and availability overview, the data processing agreement and a review of the cloud provider's audit report.

### Is Rutas Logísticas SaaS a real company?

No. Rutas Logísticas SaaS (demo) is fictitious: its policies, evidence records and security contact (a .test address) were invented for this case study.

### How many policies and evidence records does the demo company have?

10 policies split into 106 paragraphs, plus a register of 35 evidence records such as exports, screenshots and signed reviews.

### Which security domains do the demo policies cover?

Information security, access control, cryptography, incident response, business continuity, vendor management, secure development, operations and logging, personnel security, and privacy and data.

### What is the difference between a security questionnaire and a SOC 2 report?

A questionnaire is the vendor's own answers to a customer's questions; a SOC 2 report is issued by an independent CPA firm after examining the controls. Some customers accept a SOC 2 report in place of part of their questionnaire.

### Can I download the test questionnaires and the filled-in files?

Yes. The page offers the SIG-Lite-style xlsx, the CAIQ-style csv and pdf, the filled xlsx and csv drafts, the csv produced from the PDF, all the measurements in JSON and the evidence register.

### Are the filled questionnaires on the case study page already approved?

No. They are drafts pending owner approval, so every answer in them carries the draft mark.

### Who wrote the 200 test questions used in the case study?

A language model drafted them without seeing the policies, with the instruction not to paraphrase copyrighted questionnaires. That way the questions don't reuse the policies' wording, which makes the measurement more honest.

### What are the main limits of this questionnaire case study?

Fictitious company and evidence, a small control set of 50 questions, thresholds tuned on questions written by one model and labelled by one person, and human time that is estimated rather than measured.

### Why is owner approval mandatory if most citations are right?

Because the remaining errors look convincing: wrong Yes answers came with real citations and evidence. What goes to a customer is a statement by the company, so a person who knows the business has to sign off on each answer.

### Do enterprise security questionnaires usually ask about subprocessors?

Often, yes: third-party or vendor management sections tend to ask which providers handle customer data and where. A trust page that lists subprocessors, like the example, answers that ahead of time.

### What does an enterprise customer do with a completed security questionnaire?

Usually its security or procurement team reviews the answers, asks follow-up questions or for evidence on some of them, and may turn key answers into contract commitments. The exact process depends on each customer.

### Should my questionnaire answers match my trust page and contracts?

Yes, inconsistencies usually trigger follow-up questions. Generating the trust page and the answers from the same policies and evidence register, as this case does, keeps them aligned.

### What is the difference between Partial and No in these questionnaire answers?

Partial means the policy describes the control as partly in place; No means it is only planned or not in place. Neither is a failure in itself: it is the honest status the customer will weigh.

### How many Yes, Partial, No and owner-input answers did the 200 questions get?

147 Yes, 15 Partial, 10 No and 28 sent to the owner for lack of evidence, with 23 wrong or unneeded citations marked in the results chart.

### Does the demo company have an independent penetration test?

Not yet. Its trust page shows third-party penetration testing as Not yet, with an independent test planned for Q2 2027 on the roadmap. The company is fictitious.

### What security contact should a trust page include?

A way to report a vulnerability or ask a security question, usually a dedicated email. The example uses a fictitious .test address and states that there is no paid bug bounty.

### Do I need ISO 27001 to sell software to a Fortune 1000 company?

Not necessarily; requirements vary by customer, and many start with their own security questionnaire. Whether a certification is required depends on that customer and contract, and this case study does not replace any audit.

### What do the squares and dots in the results chart mean?

Each square is one real test question: 150 SIG-Lite-style on top and 50 CAIQ-style below, colored by the proposed answer. A dark dot marks a wrong or unneeded citation.

### Did importing the questionnaire from a PDF change the proposed answers?

No. The same 50 CAIQ-style questions imported from the PDF produced proposals identical to those from the CSV.

### Who built the security questionnaire case study?

Jeremy López of Jeiperd Solutions, based in the Dominican Republic (UTC-4). Contact is by email or WhatsApp from the page footer.

### Is the code of the questionnaire assistant open source?

Yes, the repository is public on GitHub under the MIT license, linked from the page footer.

### What evidence does a small SaaS typically keep to back its security answers?

Things like identity provider settings screenshots, an MFA enforcement report, a quarterly access review sign-off and an offboarding checklist. The demo register lists 35 such records, each with an ID and a date.

### Will a customer ask for proof behind my questionnaire answers?

It can happen, especially for key controls: customers may request policies, screenshots or reports, often under NDA. Keeping a dated evidence register makes those requests quick to answer.

### Why do large companies send security questionnaires to small vendors?

To assess the risk of sharing their data or systems with a third party before signing, as part of vendor risk management. A small vendor gets the same scrutiny because a breach on its side can affect the customer.

### What does self-reported controls mean on a trust page?

It means the company describes its own controls and no auditor has examined them. The example trust page says so explicitly: it is not an audit report.

### What are RPO and RTO in a business continuity plan?

RPO is the maximum amount of data, measured in time, you accept losing; RTO is the maximum time to restore the service. The example trust page offers its continuity plan with both values under NDA.

### Does a trust page stop customers from sending security questionnaires?

Not always. It can answer many repeated questions up front, but some customers will still send their own questionnaire, and a self-reported page is not an audit.
