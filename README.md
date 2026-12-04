# MontesQueue

**Your codebook, turned into a working annotation tool.** Give a coding agent your codebook and a sample document. MontesQueue guides it through building a local interface where researchers can read the source, record a judgment and save the passage that supports it. Use it for a new study or to add independent review to a tool you already use.

**[Download v1.0.0](https://github.com/LeKD6/MontesQueue/releases/download/v1.0.0/montesqueue-1.0.0.zip)** · [Getting started and starter prompt](build-annotation-environment/START-HERE.md) · [Download a sample agreement report](https://github.com/LeKD6/MontesQueue/releases/download/v1.0.0/sample-report.html)

### Bring it into your workflow

Unzip the download into your study folder. Open the folder in Codex, Claude Code or another file-aware coding agent, then paste:

> Read build-annotation-environment/SKILL.md. Help me turn my codebook into a local coding tool. Ask what I’m coding, who will code it and whether I have model ratings to compare. Show me the rules and a sample assignment before building. Keep my study data local and do not call an API.

Use synthetic or cleared materials when working with a cloud-based coding agent. The finished study can run locally; that does not make uploads to the agent private.

### What happens when coding ends?

Each coder gets a separate packet and works without seeing anyone else’s answers. When the study owner imports the last completed packet, MontesQueue generates an HTML dashboard and a CSV of the results. Researchers can inspect specific disagreements, not just an overall score. Model ratings from existing API calls can be imported separately and compared with the original human judgments.

The report chooses measures by field: exact agreement and Cohen’s kappa for categories, weighted kappa for ordered labels, and absolute-agreement ICC for numeric ratings. It also reports Krippendorff’s alpha where coders overlap. Cronbach’s alpha is available for prespecified multi-item scales, not as a measure of agreement between coders. [Team setup, API imports and interpretation](build-annotation-environment/references/team.md)

### Try the four-document example

With Python 3.9+ and base R (`Rscript`) installed, run these commands from the repository root:

```sh
cd build-annotation-environment
python3 examples/demo.py demo-owner
```

Open `demo-owner/dashboard.html`. The two coders and model run use fictional ratings. No key, account or network connection is needed. To run the checks, use `python3 examples/test_team.py` from the same folder.

MontesQueue is a workflow and offline toolkit, not a hosted multi-user service. The name pairs Montesquieu with the queue of documents waiting to be coded.

Code: [MIT](LICENSE). Documentation: [CC BY 4.0](LICENSE-DOCUMENTATION).
