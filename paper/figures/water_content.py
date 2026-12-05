"""Draw Figure 1 of the paper: the water content heat map of the paper's example.

The paper's code snippet is condensed from the Getting started page of the
documentation (docs/user-guide/getting-started.ipynb). This script runs that
notebook's code cells, which build and run the same model (sand over clay over
sand above a groundwater level held at 120 cm, weather of 2003) and end with
`ps.plot.water_content(...)`, then saves the figure that call draws.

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
exec(compile(code, str(NOTEBOOK), "exec"), {"__name__": "__main__"})  # noqa: S102

plt.gcf().savefig(OUT, dpi=150, bbox_inches="tight")
print(f"wrote {OUT.relative_to(ROOT)}")
