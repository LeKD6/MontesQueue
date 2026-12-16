# From project files to an open assignment

Use this route for an independent decision on each question for each assigned text. The agent prepares the plan, checks the inputs and opens the app. Researchers should only need to settle substantive choices and code. The commands below also work without an agent. Run them from the directory containing the working `SKILL.md`. Use the actual absolute paths in place of the capitalized examples.

## Prepare the inputs privately

1. Read the [interview guide](intake.md). Check for an existing issued folder and saved work first. If one exists, skip preparation and resume its `run.py`.
2. Preserve the source. Identify the unit and use an existing stable identifier wherever possible. Read a UTF-8 CSV directly or create a private UTF-8 CSV containing one ID and one text column. Quote multiline cells correctly. For spreadsheets, PDFs or other sources, use local tools to prepare the text and check it against the original, including tables, page boundaries and lost characters. If a facsimile or conditional logic matters, use the custom build route in the skill.
3. Keep a private crosswalk of IDs, source versions, file locations, rows or pages, transformations and any exclusions. Verify distinct IDs, expected counts and the longest text. Send only the intended source text and neutral IDs to readers. Remove embedded prior ratings and identifying information where required. Keep the crosswalk, original materials, plan and sampling details on the owner side.
4. Adapt [the sample plan](../examples/plan.json) in private storage. Replace every example rule and set `synthetic` to `false` for real work. Review the field definitions and help text for clues to hidden answers. The plan and CSV contain no model scores.

## Plan format

- `study` and `version` identify the study and fixed rules. Use 1 to 80 letters from A to Z, digits, underscores or hyphens for each ID, including fields, coders and units. Start each with a letter or digit. Use neutral aliases and a private mapping if necessary.
- `assignments` maps each coder ID to `"*"` for all records in source order, or an ordered list of unit IDs. For a solo study, use `{"solo":"*"}`. For a shared subset, generate explicit lists using the approved procedure and save any seed. Every input unit must be assigned at least once. Each reader receives all fields for their units.
- `fields` maps field IDs to the printed `question`, optional plain-language `help`, and `type`. Use `nominal` or `ordinal` with at least two distinct string `levels` in codebook order. Use `numeric` for numbers, with optional inclusive `min` and `max` bounds. Each unit gets one answer per field. Split a multi-part question into independent fields only if the study design calls for that.
- Set `allow_missing` explicitly for every field. When true, a reader can give a reason instead of a value. Set `evidence` to `none`, `optional` or `required`. The last requires one exact source excerpt for each nonmissing answer. When words recur, select the intended occurrence. Reviewers still judge whether the words support the answer.
- Supply `--csv` and column names as below, or supply one `units` object in the plan mapping unit IDs to source strings. Without column flags the headings are `id` and `text`. Only the chosen columns enter packets. Do not embed links that require sharing a private owner directory.

## Several documents per unit

Start with a file list independent of the extraction process. Match the source package against the archive, expand archives safely and record any unavailable files. Keep one copy of each byte-identical original per unit and retain a private list of aliases. Keep different versions separate even when their titles or extracted texts match. Use the approved visibility rules and remove identifying or blinded material before preparing either file.

- In [documents.csv](../examples/documents.csv), list every expected document in reading order. Use `id` for the decision unit, `document` for a stable file ID within it, and `name` for the neutral label the reader sees. Put the preferred document first.
- In [extracts.csv](../examples/extracts.csv), supply `id`, `document` and the complete readable `text`. The reader joins on both IDs. The preview rejects missing, extra, empty or repeated entries. Review extraction quality separately. A file omitted from both lists cannot be detected by the join.

```sh
python3 scripts/prepare.py examples/plan.json --documents examples/documents.csv --csv examples/extracts.csv
python3 scripts/prepare.py examples/plan.json --documents examples/documents.csv --csv examples/extracts.csv --create multi
python3 multi/readers/reader-A/run.py --open
```

Reader A gets five documents across three decisions. Use the source menu to switch documents. Saving an excerpt links it to that file, which opens when you revisit the decision. The private history and current exports include the document ID and positions within the document. Positions count Unicode code points after normalizing line endings to LF. Each unit joins its texts with two newlines. A passage must stay within a single document.

The multi-document route requires a matching server and template. Preserve issued studies and their original packets. For a source correction, version the packet, preserve decisions, and verify every saved passage against the original text and position before switching. A template replacement alone cannot recover omitted sources.

## Preview and issue

```sh
python3 scripts/prepare.py PLAN.json --csv SOURCE.csv --id-column notice_id --text-column passage
```

The preview validates the plan without issuing assignments. Compare counts with the source and check the pairwise overlap. Show one unanswered task in the conversation or a separate synthetic trial. Get any outstanding confirmation before creating a real study. Run the checks on fictional data with `python3 -B -m unittest discover -s examples` (requires base R). Verify any custom conversions separately.

```sh
python3 scripts/prepare.py PLAN.json --csv SOURCE.csv --id-column notice_id --text-column passage --create WORK
python3 WORK/readers/CODER/run.py --open
```

Choose a new private location for `WORK`. The command refuses to replace an existing folder. Keep `WORK/owner` and its copies of the blank packets private. Each coder gets only their own `WORK/readers/CODER` folder via an approved channel. An owner who is also a coder opens only their own folder. The software relies on separate private working folders and trusted computers. It does not authenticate users sharing a computer. Each app loads one reader’s entire assignment into the browser, so test memory and responsiveness with realistic synthetic sizes.

## Code, resume and return

On the coder’s computer, run `python3 run.py --open` from the issued folder. It prints the local link and uses an available port. For a fixed free port add `--port 9173`. Verify the question, blank controls, assigned count and next unfinished record. Keep the process running while coding. For a phone, use the [private bridge](mobile.md) with that port. Reload on the other device after saving. A stale submission cannot overwrite a newer decision.

Use **Previous**, **Next**, or the decision menu at the top to move between items while keeping their current status. To upgrade an existing standard reader to the new navigation, save work and stop its server. Back up the issued folder, replace its `reader.html` with `assets/reader.html` from the toolkit, then restart from that same folder. Use the matching template and server version. For this update, the v1.2.0 standard reader works with the v1.2.1 template. Custom readers need the layout change applied to their own template.

**Save draft** records editable work. **Finish and continue** locks the answer. If a correction is needed, preserve that independent return and record the correction separately. Save before closing. Stop the server with Ctrl+C and back up the whole folder privately. Resume with the same command and folder. Changing `packet.json` breaks its match with `progress.sqlite`. Restore a matching backup if the check fails.

Run `python3 run.py --export` in the reader folder. This writes `current.json` and `history.json`, including drafts, revisions and exact excerpt positions in the issued text (zero-based Unicode code points, end excluded). Incomplete work produces a reminder and no completed return. After all decisions lock, give only `return.json` to the owner. It contains the assigned texts and final answers, so use an approved private channel.

## Combine completed returns

On the owner’s computer, run the following from the toolkit for each completed file. Substitute its actual location.

```sh
python3 scripts/team.py human WORK/owner RETURN.json
```

The report opens for review at `WORK/owner/dashboard.html` after the last packet is imported. The calculations require base R. A solo reader can check coverage. Comparing human readers requires shared records. Keep the report away from ongoing independent coding. See [team instructions](team.md) for report recovery, model imports and interpretation. Do not initialize the owner folder a second time.
