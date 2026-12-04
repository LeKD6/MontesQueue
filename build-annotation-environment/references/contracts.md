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

## Release contract

- Pass schema, interaction, export, accessibility, and clean-build tests.
- Record dependencies, prompts, model identifiers where applicable, test results, and known limitations.
- Provide frozen runnable examples independent of the generating agent.
