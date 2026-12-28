# Topologic Vibe: documentation

Topologic Vibe is a single-page demo that turns natural language into 3D topology.
The user describes a shape in a chat, an LLM agent calls geometry tools built on
[TopologicPy](https://github.com/wassimj/topologicpy), and the result is drawn as a
dimensioned technical drawing next to the conversation.

| Document | Read it for |
|---|---|
| [architecture.md](architecture.md) | Modules, data flow, agent tools, session state |
| [ui.md](ui.md) | Design system, layout, animations, Streamlit constraints |
| [development.md](development.md) | Setup, configuration, verification, pitfalls, known limitations |

## What the app does

1. An empty sheet shows a headline, an illustration and three example prompts.
2. The user types a request (or clicks an example).
3. The agent replies in the chat and calls tools that create objects.
4. The drawing panel renders every object with width, depth and height dimensions,
   plus a title block with object, vertex, edge and face counts and the extents.
5. `objects` lists the session objects; `clear chat` empties the conversation only.

## Stack

| Layer | Choice |
|---|---|
| UI | Streamlit (developed on 1.69) with custom CSS and JavaScript |
| Agent | LangChain 1.x `create_agent` (LangGraph runtime) |
| Model | OpenAI through `langchain-openai`, Responses API (`gpt-6-luna` recommended) |
| Geometry | TopologicPy 0.9.58 on `topologic_core` |
| Rendering | Plotly 3D |
| Python | 3.11 |

## Quick start

From the repository root, after creating `.streamlit/secrets.toml`
(see [development.md](development.md)):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run src/app.py
```

The root `Readme.md` predates the current code; prefer this folder.
