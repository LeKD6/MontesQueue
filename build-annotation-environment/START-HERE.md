# Start coding with MontesQueue

Unzip the release into a tools folder. Keep the entire `build-annotation-environment` folder intact. Open your project in a local coding agent and give it access to that folder. For an agent that supports installed skills, you can instead copy that folder into its skills directory. The installed name is `build-annotation-environment`.

Paste this message, including the location of the toolkit if needed.

> Read build-annotation-environment/SKILL.md. Use the current project files and codebook to set up MontesQueue. Ask me about unresolved rules, who will code, how much overlap we want and whether I want phone access. Show one blank assignment. Once I confirm, prepare the folders, verify the setup and open my first assignment. Keep other ratings hidden and leave my answers blank.

If you already have an app or saved work, tell the agent which folder to resume. It should preserve your IDs and prior decisions. If you have no codebook yet, describe one decision and a close call. Ask the agent to draft the rules for your review before issuing work.

**What you need.** Python 3.9+ runs the text reader. The owner needs base R with `Rscript` for reports. [Phone access](references/mobile.md) additionally requires Tailscale. The core tools work offline. A cloud agent may process files remotely, so use only materials cleared for that agent.

**Try it first.** From the directory containing this file, run the following commands.

```sh
python3 scripts/prepare.py examples/plan.json --csv examples/notices.csv --create trial
python3 trial/readers/reader-A/run.py --open
```

The four notices are fictional. **Save draft** lets you revisit a decision. **Finish and continue** locks it. Run the second command again to resume. Open `examples/sample-report.html` for a separate example of a completed study.

[Prepare your study and export decisions](references/reader.md) · [Team reports and model comparisons](references/team.md)
