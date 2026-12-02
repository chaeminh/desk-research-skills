# Desk research skills

Claude Code skills for consultant-style desk research: collect facts broadly, triage them with the user, dig into the kept facts through conversation, then build the team-standard Excel report around the user's own "so what".

| Skill | What it does |
|---|---|
| `consulting-research/` | **Start here:** `/consulting-research <question>` runs the whole workflow by loading the three skills below. User-invoked only. |
| `research-plan/` | Turns a question into an issue tree and source plan and stops for approval. Then runs the workflow: broad collection → numbered fact tables → keep/drop → conversational deep dives → user's so what → final Excel. Includes `scripts/fetch_api.py` (OpenDART, ECOS, KOSIS, SEC EDGAR, FRED). |
| `source-logging/` | Rules for logging every number with source, date, location, and A–D grade in `research_log.json`. `scripts/validate_log.py [--stage collect\|final]` checks them. |
| `excel-format/` | `scripts/build_report.py` builds the fact bank (`--factbank`) or the final report (So what rows, kept facts, plus a 'Raw 팩트' sheet). |

API keys are read from environment variables only (`DART_API_KEY`, `KOSIS_API_KEY`, `ECOS_API_KEY`, `FRED_API_KEY`, `SEC_USER_AGENT`). Set them in `~/.zshrc`, never in this repo.
