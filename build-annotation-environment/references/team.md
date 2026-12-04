# Work with one coder, a team, or saved model ratings

Run commands from the unpacked skill directory. The study owner needs Python 3.9+ and Rscript (base R only). Coders need only the local app generated from their codebook. To see the full cycle, run `python3 examples/demo.py demo-owner` in a fresh directory and open the resulting HTML report. No account, network connection or package installation is needed once Python and R are available.

## Set up independent review

Copy [the example plan](../examples/study.json). Replace its study/version, source text or neutral locators, field definitions, and assignments. Keys are stable IDs. Freeze the plan and document versions before distributing packets. For ordinal fields list levels from low to high. List only prespecified, same-direction numeric items under `scales`; reverse-score negatively worded items according to the codebook first. Omit scales when not applicable.

1. Run `python3 scripts/team.py init owner study.json` in a private folder. The destination must be new. Back up the owner folder using your institution's approved storage.
2. Give each coder **only** their own JSON packet in `owner/packets/`, the approved source material, and the generated local coding app. Never distribute the owner folder. A packet contains no other coder's assignments, decisions, or model data. This is trusted offline exchange, not identity authentication or a multi-user server.
3. Make the app read the packet, keep recoverable drafts on the coder's device, and return a copy with one **initial, independent** decision for every assigned unit and field. Use `value: null` and a nonempty `missing` reason for an explicitly unrateable field. An untouched blank is unfinished, not a missing score. Have the app validate required evidence, conditions and additional codebook rules before exporting; the coordinator checks identity fields, assignment, labels, bounds, and completeness, not evidence quality. Keep the full event export alongside the return. Never submit assisted or adjudicated data to this import.
4. On the owner device, run `python3 scripts/team.py human owner reader-A-return.json` for each returned packet. In an integrated app, call the same importer when the owner receives a final return. It validates the whole file before committing. Reimporting identical rows is safe; applying a conflicting correction needs a documented new snapshot, not an overwrite.
5. The last return automatically produces `owner/dashboard.html` and `owner/metrics.csv`. Earlier imports report progress only. Explicit missing closes an assignment but never counts as agreement. After a successful model import the closed report refreshes. To rebuild after a reporting error, run `python3 scripts/team.py report owner`; keep private returns and owner.sqlite as the record of what was imported. A build error does not roll back a committed import: do not use an older report until the rebuild succeeds.

For shared hosting, build server-side reviewer identity, row-level assignment access, transactional finalization, conflict checks, server-side separation of model and adjudication records, and owner-only reports. Test with two accounts in separate sessions. The included runner is for separate offline packets, not a service to expose over the network.

## Feed in ratings from an API or batch job

Import existing structured results without calling the provider:

```sh
python3 scripts/team.py model owner examples/model.jsonl
```

The example fits the bundled study. For your own study write one normalized JSON object per line from your response parser. Preserve the input unit/field mapping even for out-of-order responses. Use one run ID per model, prompt version and set of inference settings. Store the prompt, settings, raw responses and error log privately under that run ID. Never include credentials or HTTP headers in the import. A failure/refusal is not a negative rating: retain its request ID and write a null value with the reason, or leave it unmatched and account for it separately.

```python
# Inside your existing API result loop. request is the saved input metadata;
# result is the parsed provider reply, not the prompt or source document.
line = dict(study=request["study"], version=request["version"], unit=request["unit"],
            field=request["field"], run=run_id, provider=provider, model=model_version,
            prompt_version=prompt_version, request_id=request_id, value=result["rating"])
print(json.dumps(line, allow_nan=False), file=output_jsonl)
```

Run the import on the owner side, including when models finish before reviewers. Model and human IDs occupy separate namespaces. Multiple runs stay separate. For a new API adapter, test invalid labels, missing and duplicate IDs, retries and out-of-order replies with synthetic results before any approved live run.

## Read the report

| Question | What the report shows |
| --- | --- |
| Did the team finish, and what was usable? | Returned versus assigned decisions; per-field nonmissing coverage by coder. Every coefficient has its own unit count. |
| Did two coders choose the same label? | Exact agreement and Cohen’s kappa on shared units. Ordinal kappa uses linear distance in the declared level order. |
| Did the team agree with partial overlap? | Krippendorff’s alpha by field, using nominal, ordinal or interval distances. Only units with two or more usable ratings contribute. |
| How close were numeric ratings? | Mean absolute difference in the original units and two-way absolute agreement, single-rating ICC(A,1). For the full roster, ICC uses only units scored by every coder. It does not describe reliability of an averaged panel. |
| How did the model compare? | Each model run versus each human, on their shared nonmissing units. This is agreement, not accuracy, unless there is a defensible independent reference. |
| Do several items form a consistent scale? | Raw Cronbach’s alpha across the declared items, separately by human coder, using complete units. It is not a statistic for agreement between coders or proof of a single underlying construct. |

Small samples, scarce labels, nonrandom overlap and correlated units limit interpretation. Unavailable coefficients stay unavailable; negative coefficients are retained. The dashboard provides descriptive point estimates, not publication-ready inference. For an inferential report, specify the sampling unit, target population and appropriate uncertainty calculation separately. For repeats within documents or people, do not treat rows as independent. For other ICC designs or multilabel, span, ranked-list or free-text tasks, specify and test a suitable comparison rather than coercing them into these defaults.

Method references: [Krippendorff’s computation guide](https://repository.upenn.edu/server/api/core/bitstreams/0421f871-f005-4322-b06a-a66bec328e3b/content), [ICC definitions](https://pingouin-stats.org/generated/pingouin.intraclass_corr.html), [Cronbach’s alpha](https://pingouin-stats.org/generated/pingouin.cronbach_alpha.html).
