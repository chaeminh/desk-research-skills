---
name: consulting-research
description: The user's one-command entry point for consultant desk research. Runs the full workflow by loading research-plan, source-logging and excel-format together. Only when the user types /consulting-research.
disable-model-invocation: true
---

# consulting-research: run the full research workflow with one command

The user typed `/consulting-research <question>`. Run the complete workflow made of the skills below. **Before doing anything else**, read these files in full. They are the rules; this file only ties them together.

1. `~/.claude/skills/research-plan/SKILL.md`: the overall flow and when to stop and wait for the user
2. `~/.claude/skills/research-plan/references/draft_standard.md`: the quality bar for the draft (sample: the user's Australian stick and robot vacuum industry study)
3. `~/.claude/skills/source-logging/SKILL.md`: how every fact is recorded in `research_log.json`, with verification levels
4. `~/.claude/skills/excel-format/SKILL.md`: the optional Excel at the end

## Order (details in the files above)

1. **Plan** (research-plan steps 1–2): purpose → MECE issue tree whose branches are the draft's sections → data items and sources → outline preview. **Stop and wait for approval.**
2. **Doc skeleton** (step 3): the first tool call after approval creates the Claude Doc with a pending block per section. Share the link.
3. **Collect deep and write, section by section** (step 4 + source-logging): 15–30 facts per section logged in `research_log.json`, then that section is written to the draft standard (governing thought → table → why → comparison → caveats → inline sources, labelled interpretation). Finish with the summary, the purpose lens (issue tree, hypotheses, questions for the team) and the unverified items.
4. **Deepen through conversation** (step 5): answer only what the user asks, update the matching section, log new facts with parent/thread. This is the most important step.
5. **Take the user's own so what word for word** (step 6).
6. **Optional Excel** (`validate_log.py --stage final` → `build_report.py`) if the user wants the team report.

If the user gives no question after `/consulting-research`, ask what to research. If `research_log.json` already holds unfinished work, ask whether to continue it or start a new topic (back up the old log before starting a new one).
