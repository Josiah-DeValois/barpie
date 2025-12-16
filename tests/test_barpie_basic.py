import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")

from barpie import barpie, barpie_simple


def test_autocomputed_percents_and_labels():
    cats = ["Alpha", "Beta", "Gamma"]
    vals = [3, 2, 1]

    fig, ax, pies = barpie(
        categories=cats,
        values=vals,
        show_percent_labels=True,
        show_bar_values=False,
    )

    bars = ax.containers[0]
    widths = [bar.get_width() for bar in bars]
    assert widths == vals

    # First pie should cover half the circle (3 of 6 total -> 50%)
    wedges = pies[0].patches
    assert pytest.approx(wedges[0].theta2 - wedges[0].theta1, rel=0.02) == 180
    fig.canvas.draw()


def test_horizontal_gap_geometry():
    cats = ["One", "Two"]
    vals = [10, 6]
    gap = 50

    fig, ax, pies = barpie(
        categories=cats,
        values=vals,
        percents=[60, 40],
        gap_px=gap,
        show_bar_values=False,
        show_percent_labels=False,
    )

    fig.canvas.draw()
    bars = ax.containers[0]
    trans = ax.transData

    max_width = max(vals)
    x_end_px, _ = trans.transform((max_width, 0))

    # Pie geometry is expressed in figure coordinates; convert to pixels
    pie_ax = pies[0]
    bbox = pie_ax.get_position()
    left_px = fig.transFigure.transform((bbox.x0, bbox.y0))[0]
    right_px = fig.transFigure.transform((bbox.x1, bbox.y1))[0]
    pie_width_px = right_px - left_px

    # Bar height in pixels -> expected pie diameter
    _, y0_px = trans.transform((0, bars[0].get_y()))
    _, y1_px = trans.transform((0, bars[0].get_y() + bars[0].get_height()))
    expected_diam_px = abs(y1_px - y0_px)

    assert abs(pie_width_px - expected_diam_px) < 2.0
    assert abs(left_px - (x_end_px + gap)) < 2.0
    fig.canvas.draw()


def test_value_axis_ticks_optional_horizontal():
    cats = ["One", "Two"]
    vals = [5, 7]

    fig, ax, _ = barpie(
        categories=cats,
        values=vals,
        show_bar_values=False,
        show_percent_labels=False,
    )
    assert len(ax.get_xticks()) == 0

    fig2, ax2, _ = barpie(
        categories=cats,
        values=vals,
        show_bar_values=False,
        show_percent_labels=False,
        show_value_axis=True,
    )
    assert len(ax2.get_xticks()) > 0
    fig2.canvas.draw()


def test_sorting_descending_by_value():
    cats = ["A", "B", "C"]
    vals = [2, 6, 3]
    pcts = [20, 60, 20]

    fig, ax, _ = barpie(
        categories=cats,
        values=vals,
        percents=pcts,
        sort="desc",
        sort_by="value",
        show_bar_values=False,
        show_percent_labels=False,
    )

    ticks = [tick.get_text() for tick in ax.get_yticklabels()]
    assert ticks == ["B", "C", "A"]
    fig.canvas.draw()


def test_value_axis_ticks_optional_vertical():
    cats = ["One", "Two"]
    vals = [8, 12]

    fig, ax, _ = barpie(
        categories=cats,
        values=vals,
        orientation="vertical",
        show_bar_values=False,
        show_percent_labels=False,
    )
    assert len(ax.get_yticks()) == 0

    fig2, ax2, _ = barpie(
        categories=cats,
        values=vals,
        orientation="vertical",
        show_bar_values=False,
        show_percent_labels=False,
        show_value_axis=True,
    )
    assert len(ax2.get_yticks()) > 0
    fig2.canvas.draw()


def test_grid_toggles():
    cats = ["One", "Two"]
    vals = [5, 7]

    fig, ax, _ = barpie(
        categories=cats,
        values=vals,
        show_value_axis=True,
        show_bar_values=False,
        show_percent_labels=False,
    )
    assert not any(line.get_visible() for line in ax.xaxis.get_gridlines())

    fig2, ax2, _ = barpie(
        categories=cats,
        values=vals,
        show_value_axis=True,
        show_bar_values=False,
        show_percent_labels=False,
        show_grid=True,
    )
    assert any(line.get_visible() for line in ax2.xaxis.get_gridlines())
    fig2.canvas.draw()


def test_barpie_simple_defaults():
    vals = [4, 6, 2]
    fig, ax, pies = barpie_simple(vals)

    labels = [tick.get_text() for tick in ax.get_yticklabels()]
    assert labels == ["Category 1", "Category 2", "Category 3"]
    assert ax.get_title() == ""
    assert len(ax.get_xticks()) == 0
    assert len(ax.texts) == 0
    assert len(fig.texts) == 0
    colors = [bar.get_facecolor() for bar in ax.containers[0]]
    assert all(color == colors[0] for color in colors)
    assert len(pies) == len(vals)
    fig.canvas.draw()


def test_highlight_fades_other_bars():
    cats = ["Excel", "Sheets", "Numbers"]
    vals = [5, 3, 2]
    pcts = [50, 30, 20]

    fig, ax, _ = barpie(
        categories=cats,
        values=vals,
        percents=pcts,
        highlight="Sheets",
        show_bar_values=False,
        show_percent_labels=False,
    )

    colors = [bar.get_facecolor() for bar in ax.containers[0]]
    # Highlighted bar keeps saturation; others are lightened
    assert colors[1] != colors[0]
    assert colors[1] != colors[2]
    fig.canvas.draw()


def test_vertical_pies_stay_below_title():
    cats = ["A", "B", "C"]
    vals = [10, 6, 4]
    pcts = [50, 30, 20]

    fig, ax, pies = barpie(
        categories=cats,
        values=vals,
        percents=pcts,
        orientation="vertical",
        gap_px=40,
        title="Test title",
        show_bar_values=False,
        show_percent_labels=True,
    )
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    title_bbox = ax.title.get_window_extent(renderer=renderer)
    first_pie_bbox = pies[0].get_position().transformed(fig.transFigure)
    # Pies should sit below the bottom of the title text
    assert first_pie_bbox.y1 < title_bbox.y0


def test_dataframe_input_when_available():
    pandas = pytest.importorskip("pandas")
    df = pandas.DataFrame({"tool": ["A", "B"], "count": [4, 6], "pct": [40, 60]})

    fig, ax, pies = barpie(
        data=df,
        category_col="tool",
        value_col="count",
        percent_col="pct",
        show_bar_values=False,
        show_percent_labels=False,
    )

    bars = ax.containers[0]
    assert [bar.get_width() for bar in bars] == [4, 6]
    assert len(pies) == 2
    fig.canvas.draw()
