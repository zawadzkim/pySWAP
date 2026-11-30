# Sensitivity analysis

`pyswap.sensitivity` runs a global sensitivity analysis of a SWAP model in one call. It uses [SALib](https://salib.readthedocs.io) for sampling and analysis, and pySWAP to apply the samples and run SWAP. There are two methods:

| Function | Method | Question it answers | Model runs |
|----------|--------|---------------------|------------|
| `run_morris` | Morris elementary effects | Which parameters matter at all? | `trajectories × (k + 1)` |
| `run_sobol` | Sobol indices (Saltelli sampling) | How much of the output variance does each parameter explain, alone and with interactions? | `n × (k + 2)` |

Here `k` is the number of parameters. The usual workflow is to screen many parameters with Morris, which is cheap, and then spend the larger Sobol budget on the few that matter.

Install with `pip install "pyswap[sa]"`. The parameters and the response function are defined as described in [Parameters and observations](parameters-and-observations.md).

## Setting up

```python
from pyswap import testcase
from pyswap.parameters import Param, ParameterSet
from pyswap.sensitivity import run_morris, run_sobol

ml = testcase.get("hupselbrook")
ml = ml.update({
    "generalsettings": ml.generalsettings.update(
        {"swmonth": 0, "period": 1, "swres": 0, "swodat": 0}  # daily output
    )
})

params = ParameterSet([
    Param("rsoil", "evaporation.rsoil", bounds=(10.0, 60.0)),
    Param(
        "ksat_top", "soilprofile.soilhydrfunc.KSATFIT[0]",
        bounds=(1.0, 100.0), transform="log10",
        also=("soilprofile.soilhydrfunc.KSATEXM[0]",),
    ),
    Param("khtop", "lateraldrainage.drafile.khtop", bounds=(5.0, 50.0)),
    Param("entres", "lateraldrainage.drafile.entres", bounds=(5.0, 100.0)),
])

def response(result):
    csv = result.csv
    return {
        "mean_gwl": csv["GWL"].mean(),
        "drainage": csv["DRAINAGE"].sum(),
        "eact": csv["EACT"].sum(),
    }
```

The bounds are the part of this setup that most affects the result. A sensitivity index describes the model **within the ranges you give**: a parameter with a range that is too narrow looks unimportant, and one with a range that is too wide looks dominant. Take the ranges from what is plausible for your site (measurements, pedotransfer functions, literature), and report them with the results.

## Screening with Morris

```python
morris = run_morris(ml, params, response, trajectories=20, seed=42)
```

This runs `20 × (4 + 1) = 100` models. The result has one row per output and parameter:

```text
      output      name  mu_star  mu_star_conf      mu  sigma
0   mean_gwl     rsoil    0.391         0.065   0.391  0.083
1   mean_gwl  ksat_top    3.753         1.758   3.753  2.399
2   mean_gwl     khtop   15.868         6.128 -15.868  8.758
3   mean_gwl    entres    5.149         0.909   5.149  1.266
...
```

(Values from a short run with 6 trajectories, for illustration.)

- `mu_star` is the mean absolute elementary effect: how much the output changes, in its own units, when the parameter moves across its range. Use it to rank parameters for each output.
- `mu` is the mean effect with its sign, so it gives the direction: here a higher `khtop` lowers the mean groundwater level. When `mu` is much smaller than `mu_star`, the effect changes sign within the range.
- `sigma` is the spread of the elementary effects. A large `sigma` relative to `mu_star` means the effect depends on the other parameters (interactions) or is non-linear.
- `mu_star_conf` is a bootstrap confidence interval for `mu_star`. If it is large compared with the differences between parameters, the ranking is not yet reliable; increase `trajectories`.

`mu_star` is in the units of the output, so compare parameters within one output, not across outputs.

Options:

- `trajectories` (default 20) sets the cost. Between 10 and 50 is usual; check whether the ranking changes when you increase it.
- `levels` (default 4) is the number of grid levels each parameter can take.
- `optimal_trajectories=m` draws `trajectories` and keeps the `m` most spread out (Campolongo's selection), which covers the parameter space better for the same number of model runs. The cost is then `m × (k + 1)`.
- `seed` makes the sample reproducible. Always set it for results you report.

## Variance decomposition with Sobol

Once Morris has shown which parameters matter, decompose the variance over that subset:

```python
important = ParameterSet([p for p in params.params if p.name in {"ksat_top", "khtop", "entres"}])

sobol = run_sobol(ml, important, response, n=256, seed=42)
```

This runs `256 × (3 + 2) = 1280` models. `n` must be a power of two. The result:

| column | meaning |
|--------|---------|
| `S1` | first-order index: the share of the output variance explained by the parameter alone |
| `ST` | total index: the share explained by the parameter including all its interactions |
| `S1_conf`, `ST_conf` | bootstrap confidence intervals |

`ST - S1` is the part of the parameter's influence that comes through interactions. A parameter with `ST` close to zero can be fixed at any value in its range without changing the output. Second-order indices are not computed.

Sobol indices need many runs to converge. Small negative `S1` values, or confidence intervals as large as the indices themselves, mean `n` is too small: double it and check that the indices settle. With `n = 16` the Hupselbrook example above gives confidence intervals larger than the indices, which is not a usable result.

## Run time

Runs go through [`run_parallel`](run-parallel.md) and use all processor cores. The Hupselbrook test case (three years, daily output) runs in under a second, so for a model like it a Morris screening of ten parameters (`20 × 11 = 220` runs) takes minutes, while a Sobol analysis of five parameters with `n = 1024` (7168 runs) can take an hour or more. Estimate the cost from the formulas above and the run time of your model before starting.

If any run fails, the analysis stops with an error listing the failed sample rows, because the methods need every run. A failure usually means a combination of parameter values that SWAP cannot handle; narrow the bounds or check the model with those values.

## Several models with the same parameters

To analyse one set of parameters over several models, for example the soil columns of a field or several sites, pass an `evaluator`: a function that replaces the default evaluation (`pyswap.parameters.evaluate`), with the same arguments. Here the model argument is a list of models, and the evaluator returns, for each sample, the list of results of all columns:

```python
import numpy as np
from pyswap.parameters import evaluate

def evaluate_columns(models, parameters, samples, silence_warnings=True):
    per_column = [
        evaluate(m, parameters, samples, silence_warnings=silence_warnings)
        for m in models
    ]
    # one entry per sample; None if any column failed for that sample
    return [
        None if any(r is None for r in results) else list(results)
        for results in zip(*per_column)
    ]

def mean_gwl(results):
    return float(np.mean([r.csv["GWL"].mean() for r in results]))

morris = run_morris(
    [ml_column_a, ml_column_b], params, mean_gwl,
    trajectories=20, seed=42, evaluator=evaluate_columns,
)
```

The response function receives whatever the evaluator returns for a sample, here a list of `Result`s. The same mechanism serves other schemes, such as running each sample over several weather years.

## What to report

For results someone else should be able to check, report the parameter ranges and transforms, the response definitions, the method with its settings (`trajectories`, `levels`, `n`) and the seed, the number of runs, the pySWAP commit and the SWAP version. Save the returned tables (`morris.to_csv(...)`) rather than only the plots: the functions return tables and do no plotting, so the figures can be made in your own analysis.
