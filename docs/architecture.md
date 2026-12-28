# Architecture

## Layout of the repository

```
src/
  app.py               Entry point: page setup, agent, chat loop, layout
  config.py            create_model(): ChatOpenAI from Streamlit secrets
  session.py           TopologicSession (objects + messages), SessionContext
  tools.py             LangChain tools that create and inspect geometry
  common.py            assign_name(): stores the name in the topology dictionary
  viewer.py            Session objects -> Plotly figure + title-block statistics
  ui.py                HTML/SVG building blocks of the visual design
  assets/style.css     All styling
  assets/fx.js         Loader, "drafting" tiles, geometry reveal
  .streamlit/config.toml   Theme
notebooks/             Early experiments; not used by the app
.devcontainer/         Python 3.11 container that runs the app on port 8501
```

## Data flow

```
chat input / example button
  -> session.add_message("user", ...)
  -> agent.stream(messages, context=SessionContext(session), stream_mode="updates")
       model step: assistant text, or "Using '<tool>' tool ..." -> chat
       tool step:  tool writes into session.items
  -> only the last assistant text is saved to the history
  -> st.rerun()
  -> viewer.build(list(session.items.values())) -> (figure, stats)
```

## Agent

Built once per browser session in `app.py` and cached in `st.session_state.agent`.
System prompt: `You are a topologicpy library assistant.`

The model is created with `use_responses_api=True`. Keep it: `gpt-6-luna` only supports
function calling in Chat Completions with reasoning disabled. With reasoning models the
first content block may not be text, so the chat loop reads `message.text` and
`message.tool_calls` instead of indexing content blocks.

## Tools (`src/tools.py`)

| Tool | Parameters (`?` = optional) |
|---|---|
| `create_vertex` | `position?`, `name?` |
| `create_edge` | `start`, `end`, `name?` |
| `create_wire` | `points` (2+), `is_closed?`, `name?` |
| `create_face` | `points` (3+), `name?` |
| `create_rectangle` | `length`, `width`, `origin?`, `name?` |
| `create_circle` | `radius`, `origin?`, `name?` |
| `create_cube` | `size` (int), `origin?`, `name?` |
| `create_prism` | `width`, `length`, `height`, `name?` |
| `create_cylinder` | `radius`, `height`, `name?` |
| `get_object_info` | `name` (coordinates for vertices, type for the rest) |
| `list_session_items` | none |
| `clear_session` | none |

Points are `[x, y, z]`. A missing name becomes `<type> <uuid4>`.

### Adding a tool

1. Write an `@tool` function in `tools.py` taking `runtime: ToolRuntime[SessionContext]`.
   The docstring is what the model sees.
2. Call `assign_name`, then `runtime.context.session.add(name, obj)`.
3. Register it in the `tools=[...]` list in `app.py` (and in its imports).

## State

- `st.session_state.topologic_session` holds `items` (name -> topology) and `messages`
  (`{"role", "content"}`). It lives in memory and is lost on page reload.
- `clear chat` removes messages but keeps objects. The `clear_session` tool removes objects.

## Viewer (`src/viewer.py`)

`build(objs)` groups the objects in a `Cluster`, restyles the TopologicPy traces, adds a
floor grid and three dimension lines around the bounding box, and uses an orthographic
camera. `uirevision` preserves the user's camera between reruns. It returns
`(figure, stats)`; `stats` feeds `ui.title_block`.
