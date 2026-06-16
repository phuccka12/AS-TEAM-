# Repository Guidelines

## Project Structure & Module Organization
This repository is split into `frontend/` and `backend/`. The React + Vite UI lives in `frontend/src/`, with static assets under `frontend/public/`. The FastAPI service lives in `backend/`; core entry points are `backend/main.py` for the API and `backend/run_websocket_agents.py` for the Band.ai agent runtime. Agent implementations are grouped in `backend/agents/`, and local seed or knowledge data lives in `backend/local_kb.json` and `backend/seed_data/`. Planning notes and design docs belong in `docs/`.

## Build, Test, and Development Commands
Frontend:
- `cd frontend && npm install` installs UI dependencies.
- `cd frontend && npm run dev` starts the Vite dev server on `http://localhost:5173`.
- `cd frontend && npm run build` creates a production bundle.
- `cd frontend && npm run lint` runs ESLint.

Backend:
- `cd backend && python3.11 -m venv venv311 && source venv311/bin/activate` creates the expected local virtual environment.
- `cd backend && pip install -r requirements.txt` installs API and agent dependencies.
- `cd backend && uvicorn main:app --reload --port 8000` runs the FastAPI app.
- `cd backend && python run_websocket_agents.py` starts the WebSocket-based agent listener.

## Coding Style & Naming Conventions
Use 4-space indentation in Python and follow existing module naming such as `band_client.py`, `price_agent.py`, and `run_websocket_agents.py`. Prefer `snake_case` for Python functions and variables, `PascalCase` for classes, and small focused modules. In the frontend, keep components in JSX, use `PascalCase` component names, and `camelCase` for hooks/state variables. Run `npm run lint` before submitting frontend changes.

## Testing Guidelines
There is no committed automated test suite yet. For frontend changes, linting is the current minimum check. For backend changes, verify endpoints manually against the local FastAPI server and exercise any affected Band mock/live flows. When adding tests, place frontend tests beside components or under `frontend/src/__tests__/`, and place backend tests under `backend/tests/` using `test_*.py`.

## Commit & Pull Request Guidelines
Git history is currently minimal (`first commit`), so no strong in-repo convention exists yet. Use conventional commit prefixes for this repo, for example `feat: add band hackathon plan`, `fix: handle band metadata parsing`, or `docs: update contributor guide`. Keep the subject line short and imperative. Pull requests should include a clear summary, affected areas (`frontend`, `backend`, `docs`), setup or env changes, and screenshots for UI updates. Link the relevant issue or task when available.

## Security & Configuration Tips
Keep secrets in `backend/.env` only; do not commit API keys or Band tokens. Treat `BAND_MODE=live` as production-like and validate credentials before testing against real services.

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **AS-TEAM-** (311 symbols, 515 relationships, 12 execution flows). Use the GitNexus MCP tools to understand code, assess impact, and navigate safely.

> Index stale? Run `node .gitnexus/run.cjs analyze` from the project root — it auto-selects an available runner. No `.gitnexus/run.cjs` yet? `npx gitnexus analyze` (npm 11 crash → `npm i -g gitnexus`; #1939).

## Always Do

- **MUST run impact analysis before editing any symbol.** Before modifying a function, class, or method, run `impact({target: "symbolName", direction: "upstream"})` and report the blast radius (direct callers, affected processes, risk level) to the user.
- **MUST run `detect_changes()` before committing** to verify your changes only affect expected symbols and execution flows. For regression review, compare against the default branch: `detect_changes({scope: "compare", base_ref: "main"})`.
- **MUST warn the user** if impact analysis returns HIGH or CRITICAL risk before proceeding with edits.
- When exploring unfamiliar code, use `query({query: "concept"})` to find execution flows instead of grepping. It returns process-grouped results ranked by relevance.
- When you need full context on a specific symbol — callers, callees, which execution flows it participates in — use `context({name: "symbolName"})`.

## Never Do

- NEVER edit a function, class, or method without first running `impact` on it.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis.
- NEVER rename symbols with find-and-replace — use `rename` which understands the call graph.
- NEVER commit changes without running `detect_changes()` to check affected scope.

## Resources

| Resource | Use for |
|----------|---------|
| `gitnexus://repo/AS-TEAM-/context` | Codebase overview, check index freshness |
| `gitnexus://repo/AS-TEAM-/clusters` | All functional areas |
| `gitnexus://repo/AS-TEAM-/processes` | All execution flows |
| `gitnexus://repo/AS-TEAM-/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
|------|---------------------|
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->
