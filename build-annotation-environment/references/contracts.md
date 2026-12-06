# Minimum contracts

## Scientific contract

- Every stored variable traces to a construct and codebook clause.
- Every required judgment appears in the interface.
- Every invalid state has a test and a plain-language message.
- Evidence offsets refer to an immutable document version.
- Derived quantities name their versioned function.

## Assistance contract

- Manual and blind modes contain no model output or loading artifact.
- Upfront suggestions never silently prefill human fields.
- Commit-then-reveal freezes the initial judgment before reveal.
- Initial human, model, and final human records remain separate.
- Model uncertainty is called an indicator unless held-out calibration is demonstrated.

## Provenance contract

- Store document, codebook, instrument, coder, session, and mode identifiers.
- Log substantive events without recording keystrokes or unrelated behavior.
- Never overwrite initial or adjudication records in the canonical event log.
- Export both materialized decisions and append-only events.

## Accessibility contract

- Use semantic controls with visible focus states.
- Provide complete keyboard operation.
- Do not rely on color alone for status or evidence ownership.
- Keep anchored descriptions available without hover.
- Support responsive document and coding panels.

## Interface contract

- Keep the current source, coding controls, evidence, and save state visible.
- Use concise labels; put definitions and method explanations in keyboard-accessible expandable help.
- Add search and progress filters when they help navigate the queue.
- Preserve the approved research unit when a case has multiple source documents. Each evidence item identifies its source and locator.
- Warn before abandoning unsaved edits, or retain a recoverable draft.
- Store decisions by study condition as well as document; switching conditions must not overwrite production coding.
- Preserve committed initial judgments and complete saved revisions across navigation and reload.
- An expandable model panel is not blinding. Evaluation builds must withhold predictions from the client until the assigned stage, and prevent exposure through mode switching.
- Test presentation improvements against a comparator with the same evidence and validation requirements.

## Source-reader contract

- Put the case or policy identity and a link to the canonical source beside the coding task. Explain the distinction between screening a record, saving a supporting passage, and issuing a case judgment when they are separate steps. Use the approved codebook for examples and borderline cases. Use fictional examples when real examples could reveal reference labels.
- Show record length and preserve source structure where possible. Recover headings, paragraphs, and page boundaries from the archived original only when they can be aligned to the frozen text. Provide a local original-layout view for archived PDFs when layout, tables, or scans matter. When alignment fails, keep the full frozen text available and identify the format limitation. Avoid silently replacing or trimming text.
- In blinded review, give readers ordinary find-in-record, page navigation, and the ability to mark their own quotations. Keep search-arm metadata, upstream screen decisions, model suggestions, and preselected or relevance-ranked excerpts out of the reviewer payload. Use the same presentation across reviewers. A default highlight can steer a judgment even if the page never displays a score.
- Reopen a saved quotation in context and use an exact page or text locator only when it can be verified. Test that the full displayed extraction and captured quote agree with the frozen text, including across paragraph boundaries, and that a reader-only redesign preserves saved answers and exports.

## Release contract

- Pass schema, interaction, export, accessibility, and clean-build tests.
- Record dependencies, prompts, model identifiers where applicable, test results, and known limitations.
- Provide frozen runnable examples independent of the generating agent.
