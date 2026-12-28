# UI and design

The interface is one view styled as a living technical drawing sheet. It was inspired by
the look of [tile.pt](https://www.tile.pt/); the logo, tiles and illustration are original.

## Tokens

| Token | Value |
|---|---|
| Blue (accent) | `#0037FF` |
| Mid / light blue | `#7C98FF` / `#CBD7FF` |
| Paper | `#F5F5F2` |
| Ink | `#0D0D0D` |
| Typeface | Host Grotesk (Google Fonts) |
| Corners | Square |
| Grid unit `--u` | `100vw / 24` (`100vw / 12` at 900px and below) |

Copy is lowercase for headings and controls. Colors are repeated in `config.toml`,
`style.css`, `ui.py` and `viewer.py`; change them together.

## Layout

```
+--------------------------------------------------------------+
| logo | topologic vibe | tiles            objects | clear chat |
+--------------------+-----------------------------------------+
| chat               | drawing (or empty-sheet hero)           |
|                    |                                         |
+--------------------+-----------------------------------------+
| input              | title block                             |
+--------------------+-----------------------------------------+
```

The panels are sized from the window height, so the page does not scroll on laptop
screens. At 900px and below the drawing moves under the chat.

## Motion (`src/assets/fx.js`)

| Effect | Trigger |
|---|---|
| Blue loader that breaks into tiles | First load; waits for the drawing panel |
| Tiles flickering behind the drawing, "drafting" rule | While `.tv-busy` is on screen |
| Tile-by-tile reveal | The `data-rev` value from `ui.revision_marker` changes |
| Logo and illustration line drawing | SVG CSS animations in `ui.py` |

A pointer-following tile trail was removed at the owner's request. Do not add it back.
`prefers-reduced-motion` disables the animations.

## Streamlit constraints

- `st.html` strips inline `<svg>`. Drawings are passed as base64 CSS background images
  (`ui._url`) and attached through classes (`.tv-logo`, `.tv-drawing`, `.t-<motif>`).
- JavaScript runs only with `st.html(..., unsafe_allow_javascript=True)`. `fx.js` guards
  itself with `window.__tv`, so reload the page after editing it.
- Styling targets `.st-key-<key>` classes from `key=` arguments. Some rules also rely on
  private `data-testid` attributes, so recheck the layout after upgrading Streamlit.
- Fixed-height containers need `flex: none` overrides on the element and its wrapper.
- The Streamlit header (menu, Stop button) is hidden on purpose.
- `ui.boot()` runs before the heavy imports in `app.py` so the loader covers them.
- Theme changes in `config.toml` need a server restart.
