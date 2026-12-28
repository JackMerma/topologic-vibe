# Development

## Setup

Python 3.11. From the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

`.streamlit/secrets.toml` at the repository root (git-ignored, never commit it):

```toml
OPENAI_API_KEY = "..."
OPENAI_MODEL = "gpt-6-luna"
```

The theme is separate and versioned: `src/.streamlit/config.toml`.

## Run

```powershell
streamlit run src/app.py
```

Run from the root so the secrets file is found. The app serves `http://localhost:8501`.
The dev container does not provide secrets; create the file inside it too.

## Verifying changes without calling OpenAI

There is no automated test suite. To exercise the UI for free, save this script outside
the repository and run it from the root with `streamlit run <path> --server.port 8502`:

```python
import runpy, sys
sys.path.insert(0, "src")
import streamlit as st
from types import SimpleNamespace as N

class FakeAgent:
    def stream(self, inp, context, stream_mode):
        import tools
        tools.create_cube.func(N(context=context), size=2)
        yield {"model": {"messages": [N(text="Done.", tool_calls=[])]}}

st.session_state.setdefault("agent", FakeAgent())
runpy.run_path("src/app.py", run_name="__main__")
```

Check the empty sheet, a created shape, the `objects` dialog, a window around
1280x620 (no page scroll) and a narrow window.

## Pitfalls

- **Do not upgrade `topologicpy` casually.** 0.9.62 and later require `pythonocc-core`,
  which is only available through conda. The symptom is `ImportError: TopologicPy
  requires PythonOCC` when a tool runs.
- TopologicPy may try to `pip install` missing helpers at import time, possibly into a
  different interpreter. `tqdm` is listed in `requirements.txt` for this reason.
- Streamlit and LangChain are not pinned. The CSS was verified on Streamlit 1.69.

## Known limitations

- Sessions are not persisted.
- The model receives only text history, not earlier tool calls or their results.
- Only the last assistant message of a turn is saved, so intermediate "Using tool"
  lines disappear after the rerun.
- `create_cube` accepts integer sizes only.
- Reusing an object name overwrites the previous object.
- Agent and tool errors are not handled in the UI; they show as Streamlit tracebacks.

## Conventions

- Commits use prefixes: `feat:`, `fix:`, `document:`.
- Code, UI copy and documentation are in English.
