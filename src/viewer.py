"""Turns session objects into a dimensioned technical drawing."""
import plotly.graph_objects as go
from topologicpy.Cluster import Cluster
from topologicpy.Plotly import Plotly
from topologicpy.Topology import Topology
from topologicpy.Vertex import Vertex

BLUE, PAPER = "#0037FF", "#F5F5F2"
FONT = "Host Grotesk, Helvetica Neue, Arial, sans-serif"


def _fmt(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def _segments(segments, color: str, width: float) -> go.Scatter3d:
    axes = [[], [], []]
    for start, end in segments:
        for axis, a, b in zip(axes, start, end):
            axis += [a, b, None]
    return go.Scatter3d(x=axes[0], y=axes[1], z=axes[2], mode="lines", hoverinfo="skip",
                        showlegend=False, line=dict(color=color, width=width))


def _dimensions(lo, hi, gap: float) -> list[go.Scatter3d]:
    """Width, depth and height lines with end ticks, offset from the bounding box."""
    tick = gap * 0.3
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    specs = [
        ((x0, y1 + gap, z0), (x1, y1 + gap, z0), (0, tick, 0), x1 - x0),
        ((x1 + gap, y0, z0), (x1 + gap, y1, z0), (tick, 0, 0), y1 - y0),
        ((x1 + gap, y0, z0), (x1 + gap, y0, z1), (tick, 0, 0), z1 - z0),
    ]
    lines, points, labels = [], [], []
    for start, end, t, size in specs:
        if size < 1e-6:
            continue
        lines.append((start, end))
        for p in (start, end):
            lines.append((tuple(a - b for a, b in zip(p, t)), tuple(a + b for a, b in zip(p, t))))
        # Label sits just outside the line
        points.append([(a + b) / 2 + c * 3.4 for a, b, c in zip(start, end, t)])
        labels.append(_fmt(size))
    if not lines:
        return []
    x, y, z = zip(*points)
    text = go.Scatter3d(x=x, y=y, z=z, mode="text", text=labels, textposition="middle center", hoverinfo="skip", showlegend=False,
                        textfont=dict(family=FONT, size=16, color=BLUE))
    return [_segments(lines, BLUE, 2), text]


def _floor(lo, hi, gap: float) -> go.Scatter3d:
    """Faint construction grid under the model."""
    n = 10
    z = lo[2]
    ax, bx, ay, by = lo[0] - gap, hi[0] + gap, lo[1] - gap, hi[1] + gap
    lines = []
    for i in range(n + 1):
        x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
        lines += [((x, ay, z), (x, by, z)), ((ax, y, z), (bx, y, z))]
    return _segments(lines, "rgba(13,13,13,0.13)", 1)


def build(objs) -> tuple[go.Figure, dict[str, str]]:
    scene = Cluster.ByTopologies(objs)
    vertices = Topology.Vertices(scene) or []
    coords = [Vertex.Coordinates(v) for v in vertices]
    lo = [min(c[i] for c in coords) for i in range(3)]
    hi = [max(c[i] for c in coords) for i in range(3)]
    size = [b - a for a, b in zip(lo, hi)]
    gap = max(size) * 0.14 or 0.5

    fig = go.Figure(data=Plotly.DataByTopology(scene))
    for trace in fig.data:
        if trace.type == "mesh3d":
            trace.update(color=BLUE, opacity=0.16, flatshading=True, hoverinfo="skip")
        elif trace.mode == "lines":
            trace.update(line=dict(color=BLUE, width=5), hoverinfo="skip")
        else:
            trace.update(marker=dict(size=6, color=PAPER, opacity=1, line=dict(color=BLUE, width=2)),
                         customdata=None, hovertext=None, hoverinfo=None,
                         hovertemplate="%{x:.2f}, %{y:.2f}, %{z:.2f}<extra></extra>")
    fig.add_traces([_floor(lo, hi, gap), *_dimensions(lo, hi, gap)])

    hidden = dict(visible=False, showspikes=False)
    fig.update_layout(
        margin=dict(l=0, r=0, b=0, t=0),
        paper_bgcolor="rgba(0,0,0,0)",
        uirevision="keep-camera",
        hoverlabel=dict(bgcolor=BLUE, bordercolor=BLUE, font=dict(family=FONT, color=PAPER)),
        scene=dict(
            xaxis=hidden, yaxis=hidden, zaxis=hidden, bgcolor="rgba(0,0,0,0)", aspectmode="data",
            # Parallel projection, as in a technical drawing
            camera=dict(projection=dict(type="orthographic"), eye=dict(x=1.02, y=1.22, z=0.78)),
        ),
    )
    stats = {
        "objects": str(len(objs)),
        "vertices": str(len(vertices)),
        "edges": str(len(Topology.Edges(scene) or [])),
        "faces": str(len(Topology.Faces(scene) or [])),
        "extents": " × ".join(_fmt(s) for s in size),
    }
    return fig, stats
