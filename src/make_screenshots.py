"""Save real terminal output of the project's commands as PNG images in screenshots/.

The commands are run for real; their output is drawn as an image of a terminal window.
Run from the repo root (after `python run_sql.py --build`):
    python -m src.make_screenshots
"""

import os
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from src.database import REPO_ROOT  # noqa: E402

OUTPUT_DIR = REPO_ROOT / "screenshots"

SCREENSHOTS = {
    "02_data_quality.png": ["run_sql.py", "sql/02_data_quality.sql"],
    "03_uppgift_1_i_ai.png": ["run_sql.py", "sql/03_uppgift_1_eda.sql"],
    "05_set_operation_except.png": ["run_sql.py", "sql/05_uppgift_2_set_operations.sql"],
    "bonus_analysis.png": ["-m", "src.bonus_analysis"],
}

# For long outputs, only keep the part that starts with this line.
START_AT = {
    "03_uppgift_1_i_ai.png": "-- i) Antal utbildningar",
    "bonus_analysis.png": "Får ansökningar samma beslut",
}
MAX_LINES = 60


def run(args: list[str]) -> str:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run(
        [sys.executable, *args], cwd=REPO_ROOT, capture_output=True, text=True, encoding="utf-8", env=env, check=True
    )
    return result.stdout


def render(command: str, output: str, path) -> None:
    lines = [f"PS the_skool_vitaliia_sivakova> {command}", *output.rstrip().splitlines()]
    width = max(len(line) for line in lines)
    fig = plt.figure(figsize=(max(8, width * 0.092), 0.2 * len(lines) + 0.4))
    fig.patch.set_facecolor("#1e1e1e")
    fig.text(0.01, 0.98, "\n".join(lines), family="DejaVu Sans Mono", fontsize=10,
             color="#d4d4d4", va="top", ha="left", linespacing=1.25)
    fig.savefig(path, dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    OUTPUT_DIR.mkdir(exist_ok=True)
    for filename, args in SCREENSHOTS.items():
        output = run(args)
        if filename in START_AT:
            output = output[output.index(START_AT[filename]):]
        output = "\n".join(output.splitlines()[:MAX_LINES])
        command = "python " + " ".join(args)
        render(command, output, OUTPUT_DIR / filename)
        print(f"Sparad: screenshots/{filename}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
