# Diagrams and drawings

Two tiers, one rule for choosing: how often the picture changes and how
much it carries.

| Tier | Use for | Lives in | Drift guard |
|---|---|---|---|
| Mermaid | Flows, sequences, and state machines in prose that change often | A fenced `mermaid` block in the document | Review: the source is the picture |
| Generated SVG | Flagship architecture plates a reader returns to | `docs/reference/images/<name>.svg`, drawn by `docs/reference/images/build.py` | `build.py --check` in CI |

## Contents

- [Mermaid](#mermaid)
- [Generated SVG plates](#generated-svg-plates)
- [CI wiring](#ci-wiring)
- [A starting build.py](#a-starting-buildpy)

## Mermaid

- Put the diagram next to the prose it explains, in a fenced `mermaid`
  block. Keep it small: one idea per diagram, about a dozen nodes at most.
- Use `flowchart`, `sequenceDiagram`, or `stateDiagram-v2`. Pick
  something else only when none of those fits.
- Do not set theme colours or `%%{init}%%` blocks. The renderer's own
  light and dark themes then both work.
- Label nodes with roles ("API service", "Primary store"), never product
  or vendor names, hostnames, or addresses.

## Generated SVG plates

A plate is an SVG drawn by code, so a change to the picture is a reviewed
change to `build.py`, and the checked-in SVG can never silently disagree
with it.

- **One generator.** `docs/reference/images/build.py` writes every plate
  beside itself. Python standard library only; no install step, no
  network, no fonts or images fetched.
- **Deterministic.** The same code writes the same bytes on every machine:
  fixed number formatting, a stable drawing order, no timestamps, random
  values, or tool version strings, `\n` line endings.
- **Opaque plate.** The first shape is a full-size background rectangle,
  so the plate reads the same on any page background.
- **Light and dark from CSS tokens.** Colours are custom properties in one
  `<style>` block, overridden under `@media (prefers-color-scheme: dark)`.
  Shapes and text use only `var(--token)`, never a literal colour.
- **Drawn glyphs, no logos.** Mark a component's role with a simple
  geometric glyph drawn in code (box, circle, cylinder). Never embed or
  trace a vendor or product logo.
- **Role-only names.** Label components by what they do. No product
  names, hostnames, IP addresses, account IDs, or personal paths.
- **Accessible.** Give each plate `role="img"`, an `aria-label`, and a
  `<title>`; say the same thing in the prose that links it.
- **`--check`.** `build.py --check` rewrites nothing; it exits `1` and
  names every SVG whose checked-in bytes differ from what the code draws.

Link a plate from the document that explains it with a relative path,
such as `![System overview](reference/images/overview.svg)` from
`docs/architecture.md`, so `check_docs.py`'s link check covers it.

## CI wiring

Run the generator in check mode next to the docs check:

```yaml
- run: python3 docs/reference/images/build.py --check
- run: python3 scripts/check_docs.py
```

To change a plate: edit `build.py`, run it, and commit the code and the
SVGs together.

## A starting build.py

Copy this to `docs/reference/images/build.py`, replace `overview()` with
the repository's own plate, and add one entry to `DRAWINGS` per SVG.

```python
#!/usr/bin/env python3
"""Draw docs/reference/images/*.svg from code. Standard library only.

Usage: build.py [--check]   (--check: exit 1 if a checked-in SVG differs)
"""
from __future__ import annotations

import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent

# Colour tokens: light by default, dark under prefers-color-scheme.
STYLE = """
svg { --plate: #ffffff; --ink: #1f2328; --muted: #59636e; --line: #8c959f; --accent: #0969da; }
@media (prefers-color-scheme: dark) {
  svg { --plate: #0d1117; --ink: #e6edf3; --muted: #9198a1; --line: #6e7681; --accent: #4493f8; }
}
.plate { fill: var(--plate); }
.box { fill: none; stroke: var(--ink); stroke-width: 1.5; }
.glyph { fill: none; stroke: var(--accent); stroke-width: 1.5; }
.arrowhead { fill: var(--line); }
.edge { stroke: var(--line); stroke-width: 1.5; marker-end: url(#arrow); }
.label { fill: var(--ink); font: 14px sans-serif; text-anchor: middle; }
.note { fill: var(--muted); font: 12px sans-serif; text-anchor: middle; }
"""


def n(value: float) -> str:
    """Fixed number formatting, so output never depends on float repr."""
    return f"{value:.1f}".rstrip("0").rstrip(".")


def glyph(kind: str, x: float, y: float) -> str:
    """Geometric role glyphs, drawn here; never a vendor logo."""
    if kind == "client":
        return f'<rect class="glyph" x="{n(x - 10)}" y="{n(y - 7)}" width="20" height="14" rx="2"/>'
    if kind == "service":
        return f'<circle class="glyph" cx="{n(x)}" cy="{n(y)}" r="8"/>'
    if kind == "store":
        return (f'<ellipse class="glyph" cx="{n(x)}" cy="{n(y - 6)}" rx="10" ry="3"/>'
                f'<path class="glyph" d="M{n(x - 10)} {n(y - 6)}v12a10 3 0 0 0 20 0v-12"/>')
    raise ValueError(kind)


def node(x: float, y: float, kind: str, role: str, note: str = "") -> str:
    parts = [f'<rect class="box" x="{n(x - 70)}" y="{n(y - 35)}" width="140" height="70" rx="8"/>',
             glyph(kind, x, y - 12),
             f'<text class="label" x="{n(x)}" y="{n(y + 14)}">{escape(role)}</text>']
    if note:
        parts.append(f'<text class="note" x="{n(x)}" y="{n(y + 29)}">{escape(note)}</text>')
    return "".join(parts)


def edge(x1: float, y1: float, x2: float, y2: float) -> str:
    return f'<line class="edge" x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"/>'


def plate(title: str, width: int, height: int, body: list[str]) -> str:
    label = escape(title, {'"': "&quot;"})
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{label}">',
        f"<title>{escape(title)}</title>",
        f"<style>{STYLE}</style>",
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto"><path class="arrowhead" d="M0 0L10 5L0 10z"/></marker></defs>',
        f'<rect class="plate" width="{width}" height="{height}"/>',
        *body,
        "</svg>",
        "",
    ])


def overview() -> str:
    return plate("System overview", 640, 160, [
        node(100, 80, "client", "Client"),
        edge(170, 80, 250, 80),
        node(320, 80, "service", "API service", "stateless"),
        edge(390, 80, 470, 80),
        node(540, 80, "store", "Primary store"),
    ])


DRAWINGS = {"overview.svg": overview}


def main(argv: list[str]) -> int:
    check = "--check" in argv
    drift = []
    for name, draw in sorted(DRAWINGS.items()):
        path, svg = HERE / name, draw()
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != svg:
                drift.append(name)
        else:
            path.write_text(svg, encoding="utf-8", newline="\n")
    for name in drift:
        print(f"{name} is out of date; run build.py and commit the result", file=sys.stderr)
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```
