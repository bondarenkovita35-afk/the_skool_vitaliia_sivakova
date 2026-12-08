"""Save charts of SQL results as PNG files in visualizations/.

Usage from Python (after the database is built):

    from src.visualize import bar_chart
    bar_chart(
        sql="SELECT utbildningsomrade, COUNT(*) AS antal FROM ansokningar GROUP BY 1 ORDER BY 2",
        title="Antal ansökningar per utbildningsområde",
        filename="ansokningar_per_omrade.png",
    )

bar_chart:     first column = labels, second column = values.
stacked_bar:   first column = labels, the remaining columns = one stacked segment each.
All charts are regenerated with:  python -m src.make_charts
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window needed
import duckdb  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from src.database import REPO_ROOT, connect  # noqa: E402

OUTPUT_DIR = REPO_ROOT / "visualizations"
BAR_COLOR = "#2a6f97"
HIGHLIGHT_COLOR = "#e07a5f"
STACK_COLORS = ["#2a6f97", "#c9d6df"]


def _query(sql: str, con: duckdb.DuckDBPyConnection | None) -> tuple[list[str], list[tuple]]:
    if con is None:
        with connect(read_only=True) as own_con:
            return _query(sql, own_con)
    relation = con.sql(sql)
    rows = relation.fetchall()
    if not rows:
        raise ValueError("Frågan gav inga rader att rita.")
    return relation.columns, rows


MAX_LABEL_LENGTH = 45


def _short(label: str) -> str:
    """Shorten very long labels (e.g. full company names) so the chart keeps its width."""
    return label if len(label) <= MAX_LABEL_LENGTH else label[: MAX_LABEL_LENGTH - 1] + "…"


def _save(fig, ax, title: str, xlabel: str, filename: str) -> Path:
    ax.set_xlabel(xlabel)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    # Title on the figure (not the axes), so long y-labels never push it out of the image.
    fig.suptitle(title, x=0.02, ha="left", fontsize=13, fontweight="bold")
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def bar_chart(
    sql: str,
    title: str,
    filename: str,
    xlabel: str = "Antal",
    highlight: str | None = None,
    value_suffix: str = "",
    con: duckdb.DuckDBPyConnection | None = None,
) -> Path:
    """Horizontal bar chart; rows are drawn top-down in query order. `highlight` colours one label."""
    _, rows = _query(sql, con)
    rows = rows[::-1]  # barh draws bottom-up
    colors = [HIGHLIGHT_COLOR if str(row[0]) == highlight else BAR_COLOR for row in rows]
    labels = [_short(str(row[0])) for row in rows]
    values = [row[1] for row in rows]

    fig, ax = plt.subplots(figsize=(10, 0.45 * len(rows) + 1.5))
    bars = ax.barh(labels, values, color=colors)
    ax.bar_label(bars, labels=[f"{v:g}{value_suffix}" for v in values], padding=3)
    return _save(fig, ax, title, xlabel, filename)


def stacked_bar(
    sql: str,
    title: str,
    filename: str,
    xlabel: str = "Antal",
    con: duckdb.DuckDBPyConnection | None = None,
) -> Path:
    """Horizontal stacked bar chart with a legend taken from the column names."""
    columns, rows = _query(sql, con)
    rows = rows[::-1]
    labels = [_short(str(row[0])) for row in rows]
    largest_total = max(sum(row[1:]) for row in rows)

    fig, ax = plt.subplots(figsize=(10, 0.45 * len(rows) + 1.8))
    left = [0] * len(rows)
    for index, column in enumerate(columns[1:], start=1):
        values = [row[index] for row in rows]
        bars = ax.barh(labels, values, left=left, label=column, color=STACK_COLORS[(index - 1) % len(STACK_COLORS)])
        # Only label segments wide enough to hold the number.
        segment_labels = [str(v) if v >= 0.05 * largest_total else "" for v in values]
        ax.bar_label(bars, labels=segment_labels, label_type="center", fontsize=8)
        left = [a + b for a, b in zip(left, values)]
    ax.legend(loc="lower right", frameon=False)
    return _save(fig, ax, title, xlabel, filename)
