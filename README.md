<div align="center">

# Guarded Text-to-SQL

### Natural-language analytics with read-only execution and hallucination checks

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

</div>

---

## Overview

Translates common business questions into SQL for a seeded DuckDB database, blocks destructive operations, requests clarification for ambiguous business terms, executes queries with row limits, and calculates confidence from generation, back-translation, and result sanity signals.

## Core capabilities

| Capability | Implementation |
|---|---|
| Schema awareness | Automatic DuckDB table and column introspection. |
| Ambiguity handling | Structured clarification instead of guessing. |
| Guardrails | Blocks DDL/DML writes, deep nesting, and unbounded result sets. |
| Execution audit | SQL, timing, rows, columns, and confidence signals. |
| Hallucination checks | Rule-based SQL back-translation and result sanity checks. |
| Evaluation | Golden questions and destructive-query tests. |

## Architecture

```mermaid
flowchart LR
Q[Question] --> S[Relevant schema]
S --> G[SQL generation]
G --> A{Ambiguous?}
A -- yes --> C[Clarification]
A -- no --> R[Guardrail middleware]
R --> D[(DuckDB read-only query)]
D --> V[Back-translation + sanity checks]
V --> O[Results + confidence]
```

## Quick start on Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,dashboard]"
Copy-Item .env.example .env
pytest -q
guarded-sql serve
```

API documentation: `http://localhost:8608/docs`

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

## Repository layout

```text
src/        application and domain logic
tests/      automated tests
data/       safe sample inputs and seed data
dashboard/  Streamlit review and analytics UI
scripts/    seed, evaluation, and demo commands
docs/       architecture notes
```

## Configuration and safety

- The default mode is offline and uses deterministic demo adapters.
- Cloud providers are optional and require keys placed only in `.env` or repository secrets.
- Sample data is synthetic. Do not upload private production logs or documents.
- Run `pytest -q` before every push.

### Example

```powershell
guarded-sql query "Which customer has the highest paid revenue?"
streamlit run dashboard/app.py
```

## GitHub

See [GITHUB_SETUP.md](GITHUB_SETUP.md) for the exact push commands and [DAILY_COMMIT_PLAN.md](DAILY_COMMIT_PLAN.md) for genuine follow-up improvements.

## License

[MIT](LICENSE)
