"""Draw Figure 1 of the paper: the water content heat map of the paper's example.

The paper's code snippet is condensed from the Getting started page of the
documentation (docs/user-guide/getting-started.ipynb). This script runs that
notebook's code cells, which build and run the same model (sand over clay over
sand above a groundwater level held at 120 cm, weather of 2003) and end with
`ps.plot.water_content(...)`, then saves the figure that call draws. It then
runs the snippet's three rainfall scenarios on that model and prints the
yearly bottom flux of each, the drainage values shown in the paper.

Run from the repository root:  pixi run -e dev python paper/figures/water_content.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "docs" / "user-guide" / "getting-started.ipynb"
OUT = Path(__file__).with_suffix(".png")

cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
code = "\n\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
ns = {"__name__": "__main__"}
exec(compile(code, str(NOTEBOOK), "exec"), ns)  # noqa: S102

plt.gcf().savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT.relative_to(ROOT)}")

# Steps 3 and 4 of the paper's snippet: rainfall scenarios and yearly drainage.
ps, ml, meteorology, weather = ns["ps"], ns["ml"], ns["meteorology"], ns["weather"]


def scale_rain(f):
    met = ps.components.MetFile(
        metfil="site.met", content=weather.assign(RAIN=weather.RAIN * f)
    )
    return ml.update({"meteorology": meteorology.update({"metfile": met})})


if __name__ == "__main__":
    results = ps.run_parallel([scale_rain(f) for f in (0.8, 1.0, 1.2)])
    drainage = [r.csv["QBOTTOM"].sum() for r in results]
    print(", ".join(f"{d:.1f}" for d in drainage))  # the line shown in the paper
