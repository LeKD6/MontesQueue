# MontesQueue

Give your coding agent a project folder and a codebook. MontesQueue helps it identify what you want to measure, ask about unresolved choices and open your first blank assignment. You can code alone, share a subset of records with independent coders, or pick up where you left off on your phone.

## Start with one prompt

Open the project in a coding agent that can read local files and run commands, such as Codex or Claude Code. Paste this message.

```text
Use MontesQueue at https://raw.githubusercontent.com/LeKD6/MontesQueue/main/SKILL.md to set up coding in this project. Read my codebook and project files first. Ask about anything still unclear, including whether I want multiple coders or phone access. Show me one unanswered task and who will code what. Once I confirm, set it up and open my queue. Keep model answers hidden and do not code for me.
```

[Read SKILL.md](SKILL.md) · [Download the toolkit](https://github.com/LeKD6/MontesQueue/releases/download/v1.3.0/montesqueue-1.3.0.zip) · [Use the download offline](build-annotation-environment/START-HERE.md) · [Sample agreement report](https://github.com/LeKD6/MontesQueue/releases/download/v1.3.0/sample-report.html)

If your assistant cannot open links, give it the downloaded folder and point it to `build-annotation-environment/SKILL.md`. A chat assistant without local file or command access can interview you and prepare a plan. Opening the app requires a computer with Python 3.9 or later. The app runs locally. Check which files your agent can send to its provider before granting access to research data. Use cleared or fictional examples for restricted projects.

## What the researcher decides

Suppose the codebook describes a judgment for each notice but the spreadsheet has one row per paragraph. The agent should flag the difference and ask which unit to use. If you choose notices, it should show you a complete notice with the question, choices and evidence rule. You can correct the setup before anyone codes.

- **Several files per decision.** [Match the attachment list to the extracted texts](build-annotation-environment/references/reader.md#several-documents-per-unit). Switch between files without changing the decision. Missing files stop setup before coding begins.
- **One coder.** Save a draft, attach supporting text and resume the first unfinished decision. Finished answers lock. The [reader guide](build-annotation-environment/references/reader.md) covers source files, backups and exports.
- **Several coders.** Choose whether everyone reads the same material, splits it or shares some records. Each coder receives a separate folder. The owner imports completed returns and gets an [agreement report](build-annotation-environment/references/team.md) when everyone finishes. Agreement requires overlap. Existing model ratings can be compared separately.
- **Phone access.** The optional [Tailscale setup](build-annotation-environment/references/mobile.md) connects a coder’s phone to that coder’s computer. Keep the computer awake and online. Reload when switching devices.

The included reader handles text with categorical, ordered or numeric responses. The agent can use its native tools to adapt an existing app or build a custom one for other designs, such as original PDF layouts or branching questions. Those builds need their own tests. [Update the layout in an existing standard reader](build-annotation-environment/references/reader.md#code-resume-and-return).

## Try it with fictional notices

From the repository root or the unpacked download, run the following commands in a fresh location.

```sh
cd build-annotation-environment
python3 scripts/prepare.py examples/plan.json --csv examples/notices.csv --create trial
python3 trial/readers/reader-A/run.py --open
```

Reader A gets four notices. Reader B gets two of those four. Use the last command again to resume. To try a finished report using fictional ratings, run `python3 examples/demo.py demo-owner` with base R (`Rscript`) installed and open `demo-owner/dashboard.html`. Run the checks with `python3 -B -m unittest discover -s examples`. No API key is needed.

The name pairs Montesquieu with the queue of documents waiting to be coded.

[MIT code license](LICENSE) · [CC BY 4.0 documentation](LICENSE-DOCUMENTATION)
