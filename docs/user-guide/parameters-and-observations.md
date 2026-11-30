# Parameters and observations

pySWAP has two tools for asking questions of a model rather than only running it: [sensitivity analysis](sensitivity-analysis.md) (which parameters do the outputs respond to?) and [parameter estimation](parameter-estimation.md) (which parameter values reproduce the measurements?). Both are built on the same small core in `pyswap.parameters`, described on this page:

- `Param` names one model parameter, says where it lives in the model and gives the range it may take;
- `ParameterSet` is an ordered list of `Param`s and writes a set of values into a copy of a model;
- `Observation` pairs a measured series with the simulated series it should be compared with;
- `Observations` collects several of them into one residual vector.

The core has no dependencies beyond pySWAP itself. Neither of the two tools changes your model in place: every evaluation works on a copy, so the model you pass in is the same after the analysis as before it.

## Installation

The analyses themselves need one extra package each:

```sh
pip install "pyswap[sa]"      # sensitivity analysis (SALib)
pip install "pyswap[pe]"      # parameter estimation (scipy)
pip install "pyswap[sa,pe]"   # both
```

Calling `run_morris`, `run_sobol` or `fit` without its extra raises an `ImportError` naming the extra to install.

### Using it from another project

Until a release contains these features, install pySWAP from the `dev` branch of the repository. Pin a commit rather than the branch name, so that your results do not change when `dev` moves on. With pixi:

```toml
[pypi-dependencies]
pyswap = { git = "https://github.com/zawadzkim/pySWAP.git", rev = "<commit sha on dev>", extras = ["sa", "pe"] }
```

With pip, or in a `requirements.txt`:

```sh
pip install "pyswap[sa,pe] @ git+https://github.com/zawadzkim/pySWAP.git@<commit sha on dev>"
```

To move to a newer version, change the commit and reinstall (`pixi install`). Record the commit in your project, next to the results it produced. SWAP itself is downloaded by pySWAP on first use, so the SWAP version is fixed by the pySWAP version you pin.

A practical layout for an analysis project is to keep the base model, the parameter set and the observations in one module of your own (for example `myproject/model.py`), and to call `run_morris`, `run_sobol` and `fit` from scripts or notebooks that import it. Then the screening, the variance decomposition and the calibration all use the same definitions.

## Addressing a parameter

A `Param` points at its location with a dotted path that starts at the model, using the same attribute names as the model components:

```python
from pyswap.parameters import Param

rsoil = Param("rsoil", "evaporation.rsoil", bounds=(10.0, 60.0))
khtop = Param("khtop", "lateraldrainage.drafile.khtop", bounds=(5.0, 50.0))
```

A path ends in either:

- an **attribute** of a component, e.g. `"evaporation.rsoil"`, `"lateraldrainage.drafile.entres"`, or `"lateraldrainage.drafile.fluxes.drares1"` for a model with drainage levels (DRAMET = 3);
- a **cell of a table**, written as the column name and the row number (counting from 0) in brackets, e.g. `"soilprofile.soilhydrfunc.KSATFIT[0]"` for the saturated conductivity of the first soil layer. Column names are written as they appear in the table (here, upper case).

To find the path of a parameter, start from the model and look at the attributes of each component, for example `ml.lateraldrainage.drafile` or `ml.soilprofile.soilhydrfunc`. A path that does not exist raises an error naming the missing part as soon as the parameter is applied, before SWAP runs.

The `name` is the label used in the results, so keep it short and unique.

### Bounds and log scales

`bounds` are always given in the units of the model parameter. For a parameter that spans orders of magnitude, such as a hydraulic conductivity, sample it on a log scale:

```python
ksat = Param(
    "ksat_top",
    "soilprofile.soilhydrfunc.KSATFIT[0]",
    bounds=(1.0, 100.0),
    transform="log10",
)
```

With `transform="log10"`, the samplers and the optimizers work with log10 of the value, so the interval from 1 to 10 gets as many samples as the interval from 10 to 100. Values written into the model are still in model units.

### One value for several locations

Some parameters are stored in more than one place. In the Mualem-van Genuchten table, for example, `KSATFIT` is the conductivity used in the fitted curve and `KSATEXM` the measured one; if you vary one without the other, the curve and the measured value no longer agree. `also` lists further paths that receive the same value:

```python
ksat = Param(
    "ksat_top",
    "soilprofile.soilhydrfunc.KSATFIT[0]",
    bounds=(1.0, 100.0),
    transform="log10",
    also=("soilprofile.soilhydrfunc.KSATEXM[0]",),
)
```

This counts as one parameter in the analysis, with one value.

## A set of parameters

```python
from pyswap import testcase
from pyswap.parameters import ParameterSet

ml = testcase.get("hupselbrook")

params = ParameterSet([rsoil, ksat, khtop])

ml_new = params.apply(ml, {"rsoil": 40.0, "ksat_top": 30.0, "khtop": 10.0})
ml_new = params.apply(ml, [40.0, 30.0, 10.0])  # the same, in the order of the set
```

`apply` returns a new model and leaves `ml` unchanged. The values are in model units, not log units. Each component on the way is rebuilt through its `update` method and validated again, so a value outside the range pySWAP allows for that attribute (for example a negative `entres`) is rejected with an error before SWAP runs, as it would be when building the model by hand. Bounds wider than what pySWAP allows therefore show up as errors in the first runs of an analysis, not as silently wrong results.

`pyswap.parameters.evaluate(ml, params, samples)` applies each row of a 2D array of values and runs all the resulting models with [`run_parallel`](run-parallel.md). It returns one `Result` per row, or `None` for a run that failed. The sensitivity functions use it internally; you can call it yourself to run your own designs (a grid, Latin hypercube samples, an ensemble around an estimate).

## What the analyses compare

Both analyses run SWAP and read its output from the `Result`. The examples on these pages use `result.csv`, the table of water balance terms and groundwater level. Its time step follows the output settings of the model: the test cases write monthly values, and for daily values set the output interval to one day:

```python
ml = ml.update({
    "generalsettings": ml.generalsettings.update(
        {"swmonth": 0, "period": 1, "swres": 0, "swodat": 0}
    )
})
```

### Responses (sensitivity analysis)

Sensitivity analysis needs each run reduced to one number, or to a few named numbers, computed by a function you write. Return a dict to analyse several outputs from the same runs:

```python
def response(result):
    csv = result.csv
    return {
        "mean_gwl": csv["GWL"].mean(),         # cm
        "drainage": csv["DRAINAGE"].sum(),     # cm over the period
        "eact": csv["EACT"].sum(),             # cm over the period
    }
```

### Observations (parameter estimation)

Parameter estimation compares measured series with simulated ones. An `Observation` holds a measured `pandas.Series` with a date index, and a function that extracts the matching simulated series from a `Result`:

```python
import pandas as pd
from pyswap.parameters import Observation, Observations

gwl_obs = pd.read_csv("gwl.csv", index_col=0, parse_dates=True)["gwl"]  # cm, negative below surface

obs = Observations([
    Observation("gwl", gwl_obs, lambda r: r.csv["GWL"]),
])
```

Residuals (simulated minus observed) are taken only on the dates present in both series, so observations may be irregular or have gaps; dates without a measurement are simply not compared. Make sure the two series have the same units and sign convention (SWAP writes groundwater level in cm, negative below the soil surface), and that the model writes output on the measurement dates (see the output settings above).

With several observations, `weight` multiplies each one's residuals. Weights put different quantities on a common scale, for example `1 / standard deviation of the measurement error`:

```python
obs = Observations([
    Observation("gwl", gwl_obs, lambda r: r.csv["GWL"], weight=1 / 5.0),       # 5 cm
    Observation("drainage", q_obs, lambda r: r.csv["DRAINAGE"], weight=1 / 0.05),  # 0.05 cm/d
])
```

`obs.rmse(result)` gives the RMSE of each observation without the weights, in the units of the observation.
