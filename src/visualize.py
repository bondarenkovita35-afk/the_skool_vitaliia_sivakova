"""Save bar charts of SQL results as PNG files in visualizations/.

Usage from Python (after the database is built):

    from src.visualize import bar_chart
    bar_chart(
        sql="SELECT utbildningsomrade, COUNT(*) AS antal FROM ansokningar GROUP BY 1 ORDER BY 2",
        title="Antal ansökningar per utbildningsområde",
        filename="ansokningar_per_omrade.png",
    )

The first column of the query is used as labels and the second as values.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window needed
import matplotlib.pyplot as plt  # noqa: E402

from src.database import REPO_ROOT, connect  # noqa: E402

OUTPUT_DIR = REPO_ROOT / "visualizations"
BAR_COLOR = "#2a6f97"


def bar_chart(sql: str, title: str, filename: str, xlabel: str = "Antal") -> Path:
    """Run a query and save its result as a horizontal bar chart."""
    with connect(read_only=True) as con:
        rows = con.sql(sql).fetchall()
    if not rows:
        raise ValueError("Frågan gav inga rader att rita.")

    labels = [str(row[0]) for row in rows]
    values = [row[1] for row in rows]

    fig, ax = plt.subplots(figsize=(10, 0.45 * len(rows) + 1.5))
    bars = ax.barh(labels, values, color=BAR_COLOR)
    ax.bar_label(bars, padding=3)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()

    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
