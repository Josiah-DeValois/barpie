# BarPie

BarPie is a tiny helper for making bar charts with right-aligned pies that show how much each bar contributes to the whole. There is deliberate spacing, formatting, and theming.

I got this idea from a couple LinkedIn posts from Morgan Depenbusch and Bill Yost. After making my own simple plot, I realized it was a lot more code for a single visualization than I was accustomed to, so I made this little helper package to do it more simply. Maybe I missed something, and something like this already exists. If so, feel free to let me know!

## Installation

```bash
pip install -e .
```


### From PyPI (recommended)
```bash
pip install barpie
```

### From GitHub (latest development version)

```bash
pip install git+https://github.com/Josiah-DeValois/barpie.git
```

## Quick start (horizontal, pies to the right)

```python
from barpie import barpie

labels   = ["Microsoft\nExcel", "Google\nSheets", "I'd rather\nnot", "Apple\nNumbers"]
counts   = [514, 148, 102, 11]
percents = [66, 21, 14, 2]  # bar / total, percent of the whole

fig, ax, pies = barpie(
    categories=labels,
    values=counts,
    percents=percents,               # optional; auto-computed from values if omitted
    colors=["#276133", "#2d8f46", "black", "#4caf50"],
    gap_px=40,
    show_bar_values=True,
    show_percent_labels=True,
    value_format="{:,.0f}",
    percent_format="{:.0f}%",
    theme="default",
)
fig.savefig("barpie-horizontal.png", dpi=150, bbox_inches="tight")
```

## Core usage

```python
barpie(
    categories=None, values=None, percents=None,
    data=None, category_col=None, value_col=None, percent_col=None,
    colors=None, palette=None, theme="default", remainder_color=None,
    orientation="horizontal", sort=None, sort_by="value",
    gap_px=40, pie_diameter_mode="bar_height", pie_diameter_px=None,
    show_bar_values=True, show_percent_labels=True, show_value_axis=False, show_grid=False,
    value_format="{:,.0f}", percent_format="{:.0f}%",
    figsize=(8, 4), dpi=None,
    bar_kwargs=None, pie_kwargs=None,
    highlight=None, highlight_color=None, inner_radius=0.0,
    legend=False, title=None, xlabel=None, ylabel=None,
    savepath=None,
)
```

- Accepts plain sequences or a pandas DataFrame (`data=...` with `category_col/value_col/percent_col`).
- Percents auto-compute from values if omitted; validation ensures they sum to ~100.
- Orientation: horizontal (default) or vertical.
- Sorting: `sort="asc"|"desc"` with `sort_by="value"|"percent"`.
- Geometry: pixel-perfect gap control (`gap_px`) and pie sizing (`pie_diameter_mode="bar_height"|"fixed_px"`).
- Formatting toggles: `show_bar_values`, `show_percent_labels`, `show_value_axis`, `show_grid`, `value_format`, `percent_format`.
- Styling: themes (`default`, `minimal`, `dark`, `presentation`), colorblind palette, custom palettes/colors, donut pies (`inner_radius`), highlight a single bar/pie (`highlight="Excel"`).
- Output: returns `(fig, ax, pie_axes)` so you can annotate further; optional `savepath`/`dpi`.

## Examples

- `examples/example_usage.ipynb` – vertical layout with fixed pie sizes, sorting, donut style, and colorblind palette.
- Horizontal browser share (rendered from the notebook and saved to `examples/browser-share-horizontal.png`):

![Horizontal browser share example](examples/browser-share-horizontal.png)

## Advanced usage patterns

```python
# DataFrame input with sorting, donut pies, and a legend
import pandas as pd
from barpie import barpie

df = pd.DataFrame(
    {"tool": ["Excel", "Sheets", "Numbers"], "count": [514, 148, 11]}
)

fig, ax, pies = barpie(
    data=df,
    category_col="tool",
    value_col="count",
    sort="desc",
    orientation="horizontal",
    inner_radius=0.35,        # donut style
    theme="presentation",
    legend=False,              
    highlight="Excel",
    savepath="barpie-report.png",
    dpi=200,
)
```

### Notes

- `colors` can be a single color, a list matching `categories`, or a palette name (`"colorblind"`, `"default"`, `"dark"`, `"minimal"`, `"presentation"`). Pass a single color string (e.g., `colors="#4a5568"`) to make every bar/pie match.
- `bar_pies` remains available as a backwards-compatible alias to `barpie`.
- Uses Matplotlib only; pandas is optional for DataFrame input.

### Parameter examples

- `categories`: `["A", "B", "C"]`
- `values`: `[10, 6, 4]`
- `percents`: `[50, 30, 20]` or `[0.5, 0.3, 0.2]`
- `data`: `pandas.DataFrame([...])` or iterable of tuples/mappings
- `category_col` / `value_col` / `percent_col`: `"team"`, `"count"`, `"pct"`
- `colors`: `"#2563eb"` (single color), `["#2563eb", "#f97316"]`, `"colorblind"`
- `palette`: `"default"`, `"minimal"`, `"dark"`, `"presentation"`, `"colorblind"`
- `theme`: `"default"`, `"minimal"`, `"dark"`, `"presentation"`
- `remainder_color`: `"#e5e7eb"`
- `orientation`: `"horizontal"`, `"vertical"` (all options shown)
- `sort`: `"asc"`, `"desc"`, or `None` (all options shown)
- `sort_by`: `"value"`, `"percent"` (all options shown)
- `gap_px`: `20`, `40`, `60`
- `pie_diameter_mode`: `"bar_height"`, `"fixed_px"` (all options shown)
- `pie_diameter_px`: `32`, `48` (used when `pie_diameter_mode="fixed_px"`)
- `show_bar_values` / `show_percent_labels` / `show_value_axis` / `show_grid`: `True` or `False`
- `value_format`: `"{:,.0f}"`, `"${:,.0f}"`, or `lambda v: f"{v:.1f} units"`
- `percent_format`: `"{:.0f}%"` or `lambda p: f"{p:.1f}%"`
- `figsize`: `(8, 4)`, `(10, 5)`
- `dpi`: `100`, `150`, `200`, or `None` for Matplotlib default
- `bar_kwargs` / `pie_kwargs`: e.g., `{"alpha": 0.9}`, `{"startangle": 90}`
- `highlight`: `"A"`, `"Category 1"`, or index `0`
- `highlight_color`: `"#f97316"`
- `inner_radius`: `0.0` (full pie) through `0.75` (donut)
- `legend`: `True` or `False`
- `title`: `"My chart title"` or `None`
- `xlabel` / `ylabel`: `"X label"`, `"Y label"`, or empty string
- `savepath`: `"barpie.png"`, `"reports/output.svg"`, or `None`

### Minimal one-liner

For a barebones horizontal chart with auto-labeled categories (`Category 1`, `Category 2`, ...), no title/axes/ticks, and a single default color:

```python
from barpie import barpie_simple

fig, ax, pies = barpie_simple([50, 30, 20])
```

## Development

- Run tests: `pytest`.
- The code is designed for notebook and script workflows; `barpie` returns figure + axes to keep customization open.

## Project layout

- `src/barpie/` – package source (`barpie` entry point, utils, themes).
- `examples/` – example notebook
- `tests/` – validation and layout checks (Agg backend).
