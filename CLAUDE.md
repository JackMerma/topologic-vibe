# Topologic Vibe

Streamlit demo: a chat drives an LLM agent that creates TopologicPy geometry, drawn in 3D.

Read before changing code:

- [docs/README.md](docs/README.md): overview and stack
- [docs/architecture.md](docs/architecture.md): modules, data flow, tools, state
- [docs/ui.md](docs/ui.md): design system and Streamlit constraints
- [docs/development.md](docs/development.md): setup, verification, pitfalls

## Essentials

- Run from the repository root: `streamlit run src/app.py`.
- Secrets live in `.streamlit/secrets.toml`; never read them out or commit them.
- Keep `topologicpy==0.9.58` (newer releases need conda-only `pythonocc-core`).
- Commit prefixes: `feat:`, `fix:`, `document:`.
- Update `docs/` when behavior changes.
