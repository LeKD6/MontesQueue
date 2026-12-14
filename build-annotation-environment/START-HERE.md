# MontesQueue

Give your coding agent a codebook and an example document. This skill helps it build or adapt a local tool for recording judgments, saving evidence and comparing ratings. You decide what counts as evidence and whether coders may see suggestions.

**Start a project.** Unzip the download into your working project. Open the project in Codex, Claude Code or another agent that can read local files. Paste this prompt:

> Read build-annotation-environment/SKILL.md. Help me turn my codebook into a local coding tool. Ask what I want to code, who will code it, and whether I have model ratings to compare. Show me the coding rules and a sample assignment before you build. Keep my data local and do not call an API.

If you already have a coding app, add: “Keep my existing interface, IDs and saved work. Add independent coder packets and an agreement report.” Use a synthetic or cleared example if your agent sends file contents to a remote service; local storage alone does not make an agent confidential.

**Try the report first.** Open `examples/sample-report.html` from the download. To reproduce it, run the following from the skill folder on a computer with Python 3.9+ and Rscript. The example uses four fictional notices, two human rating sets and one simulated API batch.

```sh
python3 examples/demo.py demo-owner
```

Open `demo-owner/dashboard.html`. All calculations run locally. For your own data, see [team setup and API imports](references/team.md). Share individual packets with coders; keep study-owner files and reports private. The ZIP contains the builder, not a hosted service.

**Continue on your phone.** Follow [phone setup](references/mobile.md) to try the four fictional notices, then connect a compatible coding app through Tailscale Serve. One reviewer can switch between devices without moving the study folder. The computer must stay awake and connected.
