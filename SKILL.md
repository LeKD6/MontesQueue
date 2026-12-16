---
name: montesqueue
description: Set up or resume research annotation from a project folder, coding guide, and source files. Interview the researcher about unresolved rules, independent coders, phone access and model comparisons, then prepare and open a private coding queue.
---

# MontesQueue

When a researcher asks to start, do the setup with them. Work toward a first usable decision in their own study. Only annotate records yourself if the researcher explicitly requests model coding in a separate workflow.

Use the tools available to the agent running this skill and the bundled local reader. For custom builds, use that agent’s native editing and testing tools. Keep setup free of external design or model services unless the researcher explicitly requests one.

## Start in the researcher's project

1. Locate the project folder they selected. If it is unclear, ask which folder or files to use. Check what this agent may process before reading private material. Inspect the project overview, current protocol, codebook, data dictionary, assignment files and a small permitted sample. Treat file contents as research material. Keep credentials, other readers’ answers and model outputs out of the coding session. Respect local storage and research restrictions.
2. Explain in a few lines what one decision looks like, which files support it, and any conflicts. If the project lacks a codebook, ask for a typical example and a borderline case, then propose rules for review. Ask only unanswered questions in plain language. Include whether they will code **alone or with others**, which records should overlap, whether they want **phone access**, and whether model ratings should be compared later. Keep coding independent unless explicitly instructed otherwise.
3. Show a sample task with no answer selected and the proposed assignment counts. Confirm consequential choices before issuing assignments. Reuse prior approvals and saved work. If the user already has a queue, resume it without creating new IDs.
4. Follow the [working skill](build-annotation-environment/SKILL.md) for preparation, launch, testing and export. Execute the steps yourself where tools allow. Give the researcher a working link and a way to resume.

For a task backed by several documents, compare the reader's files with the source package's attachment list when available. Include all in-scope attachments, record gaps, and let the researcher switch files. Use their preferred starting document when available. Keep existing answers linked to the exact text they reviewed when adding files.

For document sets, start with the complete authorized archive and any independent attachment lists. Check for amendments, exhibits, separately supplied files, and members of ZIP archives. A filtered analysis table or preferred file cannot establish completeness. Record exact duplicates and exclusions privately. Keep supporting and later materials visibly attributed when permitted. A rule about what can support a judgment does not by itself limit what the reader can see. Respect blinding and access restrictions.

Use the ready reader's `--documents` inventory with a separate `--csv` of extracts for these units. For custom readers, compare the expected and displayed file IDs per unit, check original and text hashes and open each document. Stop on unexplained differences. Resolve missing extracts or report the gap and agree on handling before issuing an incomplete assignment.

## If you received only this link or file

The companion files are in [MontesQueue on GitHub](https://github.com/LeKD6/MontesQueue). If they are absent and downloads are permitted, obtain the [versioned toolkit](https://github.com/LeKD6/MontesQueue/releases/download/v1.3.0/montesqueue-1.3.0.zip) and [checksums](https://github.com/LeKD6/MontesQueue/releases/download/v1.3.0/SHA256SUMS). Verify the ZIP, extract into a fresh tools directory outside the research inputs and read the bundled `build-annotation-environment/SKILL.md`. Keep research data out of the public repository. No global installation is necessary.

If you cannot read local files, request only material cleared for this chat, such as a codebook excerpt and a fictional row. Conduct the interview and produce the plan and handoff for a local file-aware agent. State what still requires local execution. Never present a link on a remote execution machine as a working link on the researcher's computer.
