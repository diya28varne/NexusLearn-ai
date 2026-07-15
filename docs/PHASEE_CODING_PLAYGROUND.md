# Phase E — Coding Playground

## Summary

Monaco-based coding playground with sandboxed execution, AI code review, and Digital Twin `coding_ability` updates.

## Backend

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/code/run` | Execute Python or JavaScript (5s timeout) |
| POST | `/api/v1/code/review` | AI review with score, issues, hints, complexity |
| GET | `/api/v1/code/submissions/me` | Recent runs and reviews |

### Sandbox

- **Python:** subprocess with blocked `os`, `subprocess`, `eval`, etc.
- **JavaScript:** requires Node.js on the server
- Production: replace with Docker sandbox (documented in roadmap)

### Twin Integration

- Successful run → `coding_ability` +0.03
- AI review → adjusts ability based on review score

## Web

- **http://localhost:3000/playground** — Monaco editor, Run, AI Review

Install Monaco (first time):

```bash
cd web-dashboard
npm install @monaco-editor/react
```

## Tests

```bash
cd backend
.venv\Scripts\python -m pytest tests/integration/test_api_phase_e_code.py -v
```

## Next Phase

Phase G — Teacher / Admin / Parent Dashboards
