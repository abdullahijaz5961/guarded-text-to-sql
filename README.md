<div align="center">

# 🗄️ Guarded Text-to-SQL

### Safe Natural-Language Analytics with Query Validation and Confidence Scoring

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Service-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![DuckDB](https://img.shields.io/badge/DuckDB-Analytics-FFF000?style=for-the-badge&logo=duckdb&logoColor=000000)](https://duckdb.org/)
[![SQL](https://img.shields.io/badge/SQL-Validated-4479A1?style=for-the-badge&logo=postgresql&logoColor=white)](https://en.wikipedia.org/wiki/SQL)
[![License](https://img.shields.io/badge/License-MIT-F7DF1E?style=for-the-badge)](LICENSE)

**A guarded natural-language-to-SQL system designed to prioritise safety, transparency, and result validation.**

</div>

---

## Overview

Guarded Text-to-SQL converts natural-language analytics questions into validated read-only SQL.

The system inspects the active database schema, identifies ambiguity, generates a candidate query, applies structural and security checks, explains the query in plain language, executes it within controlled limits, and validates the resulting data.

When a question cannot be interpreted confidently, the system requests clarification rather than producing an unsafe query.

## Architecture

```mermaid
flowchart LR
    Q[Natural-Language Question] --> I[Intent and Ambiguity Analysis]
    S[Database Schema] --> C[Schema Context Builder]
    I --> G[SQL Generator]
    C --> G

    G --> V[Security and Structure Validator]
    V -->|Rejected| X[Safe Error or Clarification]
    V -->|Approved| E[Read-Only Execution]

    E --> R[Result Sanity Checks]
    R --> B[SQL Back-Translation]
    B --> F[Confidence Scoring]
    F --> O[Query, Explanation, and Results]
```

## Core Capabilities

| Capability | Description |
|---|---|
| Schema introspection | Extracts tables, columns, relationships, and data types |
| Natural-language interpretation | Maps analytical questions to schema concepts |
| Ambiguity detection | Requests clarification when multiple interpretations are possible |
| Read-only enforcement | Blocks inserts, updates, deletes, DDL, and unsafe operations |
| Query validation | Checks structure, referenced tables, columns, and complexity |
| Automatic limits | Restricts result volume and expensive query behaviour |
| SQL back-translation | Explains generated queries in readable language |
| Result validation | Detects empty, suspicious, or inconsistent output |
| Multi-query agreement | Compares alternative query interpretations when needed |
| Confidence scoring | Combines schema alignment, safety, execution, and result signals |
| Auditability | Preserves the generated query and validation decisions |

## Safety Controls

- read-only query enforcement;
- statement-type validation;
- table and column verification;
- configurable row limits;
- restricted nesting and query depth;
- blocked multi-statement execution;
- controlled database connections;
- timeout and execution safeguards;
- ambiguity-based refusal.

## Engineering Highlights

- DuckDB analytics database
- SQLite fallback
- Runtime schema introspection
- Typed request and response models
- SQL structural validation
- Plain-language query explanation
- Result-level sanity checks
- Confidence score breakdown
- FastAPI interface
- Seeded relational sample data
- Deterministic offline operation
- Automated safety tests

## Technology Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| Database | DuckDB with SQLite fallback |
| Validation | Pydantic and SQL safety checks |
| Configuration | Environment variables |
| Storage | Local relational database |
| Deployment | Docker |
| Testing | Pytest |

## Design Principles

1. Generating SQL is only one stage of a safe analytics workflow.
2. Ambiguous questions should produce clarification rather than speculation.
3. Generated queries must remain read-only and explainable.
4. Result quality should be validated after execution.
5. Confidence should reflect multiple independent safety and quality signals.

## Security

- The service blocks write operations and schema modification.
- Database credentials are stored outside source control.
- Access should be limited to approved schemas and views.
- Sensitive columns should be excluded from the exposed schema context.
- Production deployments should use read-only database accounts.

## License

This project is licensed under the [MIT License](LICENSE).

<div align="center">

**Guarded Text-to-SQL — natural-language analytics with explicit safety boundaries.**

</div>
