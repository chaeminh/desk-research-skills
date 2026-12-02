---
name: consulting-research
description: The user's one-command entry point for consultant desk research. Runs the full workflow by loading research-plan, source-logging and excel-format together. Only when the user types /consulting-research.
disable-model-invocation: true
---

# consulting-research: run the full research workflow with one command

The user typed `/consulting-research <question>`. Run the complete workflow made of the three skills below. **Before doing anything else**, read all three SKILL.md files in full. They are the rules; this file only ties them together.

1. `~/.claude/skills/research-plan/SKILL.md`: the overall flow and when to stop and wait for the user
2. `~/.claude/skills/source-logging/SKILL.md`: how every fact and number is recorded in `research_log.json`
3. `~/.claude/skills/excel-format/SKILL.md`: the fact bank Excel and the final report

## Order (details in the files above)

1. **Plan** (research-plan steps 1–2): issue tree, data items, sources, question blocks. **Stop and wait for approval.**
2. **Collect broadly** (research-plan step 3 + source-logging): 10–20 facts per question, every one logged with source and grade.
3. **Show numbered fact tables and stop** (research-plan step 4 + excel-format `--factbank`).
4. **Keep/drop, then dig into kept facts through conversation** (research-plan step 5). This is the most important step.
5. **Take the user's own so what word for word** (research-plan step 6).
6. **Final Excel** (`validate_log.py --stage final` → `build_report.py`).

If the user gives no question after `/consulting-research`, ask what to research. If `research_log.json` already holds unfinished work, ask whether to continue it or start a new topic.
