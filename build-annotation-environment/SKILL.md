---
name: build-annotation-environment
description: Generate a tailored, local, and auditable research annotation application from a codebook or measurement protocol. Use when a researcher asks to build or revise a qualitative coding tool, document-labeling interface, human or LLM-assisted annotation workflow, evidence-linked measurement instrument, or reproducible local coding app for social-science research.
---

# MontesQueue: Build an Annotation Environment

Turn a researcher-confirmed measurement protocol into a local application, acceptance suite, export contract, and frozen release. Treat the codebook as a scientific specification, not decorative documentation.

## Workflow

For an existing coding project, keep its codebook, saved work and export names. Add only the missing pieces. For a quick trial with no data or API key, run `python3 examples/demo.py demo-owner` from this skill folder (Python 3.9+ and base R on PATH), then open `demo-owner/dashboard.html`.

### 1. Inspect the research materials

Read the codebook, source-document examples, intended analysis, existing variables, and privacy constraints. Identify unresolved scientific judgments. Do not bury them inside implementation defaults.

Read [references/intake.md](references/intake.md) for the required intake. Ask only unanswered questions. Stop before building if a missing answer would change the unit, construct, evidence rule, assistance protocol, or export.

Ask who will code independently, which units overlap, when the study closes, and whether model ratings already exist or will come from an API. Confirm each field's measurement level before looking at agreement. A single human coder is a valid design. Do not invent a second coder or present model agreement as human reliability.

### 2. Confirm the specification

Copy [assets/instrument-spec.template.json](assets/instrument-spec.template.json) into the project and complete it from the confirmed answers. Preserve unresolved theory choices as explicit `open_questions` rather than inventing a convenient answer.

Run:

```bash
python3 scripts/validate_spec.py path/to/instrument-spec.json
```

Do not start application generation until validation passes and the researcher confirms the human-readable specification summary.

### 3. Create the acceptance contract

Copy [assets/acceptance-matrix.template.csv](assets/acceptance-matrix.template.csv). Give every codebook clause and interface rule a stable requirement ID. Trace each requirement through:

```text
construct -> codebook clause -> interface control -> validation rule -> stored field -> export
```

Read [references/contracts.md](references/contracts.md) for the minimum scientific, assistance, provenance, and accessibility requirements.

### 4. Build the smallest sufficient local application

Prefer a local-first application with device-local storage unless the confirmed workflow requires shared infrastructure. Keep the source document visually central. Build only the controls required by the construct and workflow.

Review the interface as a first-time coder. Explain the study object, what counts as one judgment, what evidence to look for, and how record-level decisions feed into the final label. Test the reader on both a typical source and the longest or least structured one. For document-heavy or blinded studies, follow the [source-reader contract](references/contracts.md#source-reader-contract).

Required defaults:

- exact evidence capture linked to construct IDs;
- plain-language validation messages;
- immutable codebook and instrument versions after coding begins;
- append-only substantive events;
- separate current-state and event exports;
- deterministic derived quantities;
- keyboard-accessible semantic controls;
- clear synthetic-data labels in demonstrations; and
- no run-time model dependency unless the researcher explicitly enables it.

### 5. Enforce assistance modes

Support only the confirmed modes:

- **Manual production**: do not compute, load, or display model output.
- **Blind**: keep evaluated model output absent during the authoritative human judgment.
- **Upfront assistance**: show the suggestion without prefilling the human response unless explicitly required.
- **Commit then reveal**: freeze label, evidence, confidence, and timestamp before revealing the model. Preserve initial and final judgments separately and require a reason for substantive changes.

Never describe an assisted human label as an independent reference annotation.

For commit-then-reveal, create the independent return from the immutable pre-reveal snapshot, not from the most recent screen state. Only that snapshot may carry the packet stage `initial_independent`. Export assisted, revised, and adjudicated judgments separately.

### Optional phone access for one reviewer

When a researcher wants to switch between phone and desktop, follow [phone setup](references/mobile.md). Use the existing server and saved assignment where compatible. Check that the same answer and revision appear after switching devices. Preserve the blinding rules, exact evidence, exports and conflict handling. Test a narrow screen, connection loss and stale edits using fictional data. The optional bridge serves only a single reviewer’s app. Never expose an owner workspace or start sharing without authorization.

### Run a team study or bring in API ratings

Follow [Team coding and agreement](references/team.md) for the working packet, import and automatic report tools. Connect the generated interface's final-submit/export action to its assigned packet, then import completed returns on the study owner's device. For simultaneous hosted coding, implement and test authenticated assignments separately. A profile switch is not access control. Keep adjudication and after-reveal edits out of the independent report. The report belongs to the owner, outside any reviewer bundle.

For model comparisons, accept existing API outputs through the documented JSONL adapter. Never send text to a provider just because the researcher asked to import scores. If new calls are explicitly requested, confirm corpus permissions, provider, model, budget and retry cap before transmission; keep keys on the owner side. Join replies to the original request mapping, not output order.

### 6. Verify and freeze

Run the complete acceptance suite and a clean build. Inspect failures against the independent requirement table, not the generator's own explanation. Record manual interventions, dependency versions, application hash, test results, and known limits in a copy of [assets/release-manifest.template.json](assets/release-manifest.template.json).

Do not claim success because the interface looks plausible. A qualifying release must pass its scientific and export contracts.

### 7. Deliver the research artifact

Deliver:

1. confirmed instrument specification;
2. runnable local application;
3. acceptance matrix and test results;
4. annotation and event export schemas;
5. frozen release manifest;
6. synthetic or redistributable demonstration records; and
7. a short run path for researchers who do not use the generating agent.

Report open scientific questions and unimplemented requirements plainly.
