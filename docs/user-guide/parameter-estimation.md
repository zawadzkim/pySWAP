# Parameter estimation

`pyswap.estimation.fit` adjusts a set of model parameters so that the simulation matches observations as closely as possible, by minimizing the sum of squared (weighted) residuals. It uses the optimizers of [scipy](https://docs.scipy.org/doc/scipy/reference/optimize.html) and offers two methods:

| `method` | Optimizer | Searches | Uncertainty |
|----------|-----------|----------|-------------|
| `"least_squares"` (default) | `scipy.optimize.least_squares`, trust-region with bounds | locally, from a starting point | standard errors and correlations from the Jacobian |
| `"differential_evolution"` | `scipy.optimize.differential_evolution` | the whole parameter space | none |

Install with `pip install "pyswap[pe]"`. The parameters and the observations are defined as described in [Parameters and observations](parameters-and-observations.md).

## A first fit

```python
import pandas as pd
from pyswap import testcase
from pyswap.parameters import Param, ParameterSet, Observation, Observations
from pyswap.estimation import fit

ml = testcase.get("hupselbrook")
ml = ml.update({
    "generalsettings": ml.generalsettings.update(
        {"swmonth": 0, "period": 1, "swres": 0, "swodat": 0}  # daily output
    )
})

params = ParameterSet([
    Param("khtop", "lateraldrainage.drafile.khtop", bounds=(5.0, 50.0)),
    Param("entres", "lateraldrainage.drafile.entres", bounds=(5.0, 100.0)),
])

gwl_obs = pd.read_csv("gwl.csv", index_col=0, parse_dates=True)["gwl"]
obs = Observations([Observation("gwl", gwl_obs, lambda r: r.csv["GWL"])])

est = fit(ml, params, obs, x0=[25.0, 20.0])
```

`x0` is the starting point in model units; without it, the fit starts in the middle of the bounds (in log units for log-scaled parameters). The fit only ever runs SWAP with values inside the bounds.

## Reading the result

`fit` returns a `FitResult`:

```python
est.success, est.message, est.nfev   # did the optimizer converge, why it stopped, number of runs
est.summary()                        # value and standard error per parameter
est.correlation                      # parameter correlation matrix
est.rmse                             # RMSE per observation at the estimate, in its units
est.model                            # the model with the estimated values
est.result                           # the simulation at the estimate
```

For a synthetic test (weekly groundwater levels from a run with `khtop = 15` and `entres = 40`, plus noise with a standard deviation of 2 cm):

```text
     name      value  se_sample_space
0   khtop  17.219159         5.286848
1  entres  52.487306        26.184943

           khtop    entres
khtop   1.000000  0.997751
entres  0.997751  1.000000

{'gwl': 1.94}
```

The RMSE equals the noise, and both true values lie within about one standard error of the estimates. The correlation of 0.998 explains why the standard errors are large: in the Hooghoudt equation a higher conductivity can be compensated by a higher entrance resistance, so groundwater levels alone cannot tell the two apart. This is the most important thing to check after a fit. A correlation close to ±1 means the observations determine a combination of the two parameters, not each of them; fix one of them from other information, add observations that respond to them differently, or estimate only one.

Notes on the standard errors:

- They are in the space the optimizer works in: for a `log10` parameter, the standard error is that of log10 of the value. A standard error of 0.1 then means a factor of about 1.26 either way.
- They come from a linear approximation at the optimum and assume independent residuals. Residuals of daily series are usually strongly autocorrelated, which makes these standard errors too small. Thinning the observations (for example to weekly values, as above), or treating the standard errors as a lower bound, is more honest than reporting them as they are.
- `differential_evolution` does not provide them (`se` and `correlation` are `None`).

Always look at `est.result` against the observations as well: a good RMSE with a systematic error (a wrong seasonal pattern, a level that is always too high in winter) points at a problem in the model structure or its boundary conditions, which no parameter values will solve.

## Local or global search

`least_squares` is fast and gives the uncertainty, but it finds the nearest minimum from the starting point. If different starting points give different estimates, the objective function has several minima; use `differential_evolution`, which searches the whole space within the bounds:

```python
est = fit(
    ml, params, obs,
    method="differential_evolution",
    maxiter=30, popsize=10, seed=1,
)
```

Extra keyword arguments go to the scipy function (`maxiter`, `popsize`, `tol`, `seed`, ...). The cost is about `popsize × k` runs per generation, up to `maxiter` generations, plus a final local polish (switch it off with `polish=False`). A run that fails counts as the worst possible fit instead of stopping the search. A common combination is a global search first and `least_squares` started from its result (`x0=est.values`) to get the standard errors.

## Settings for SWAP

- `diff_step` (default `1e-2`) is the relative step used to compute the derivatives by finite differences. SWAP solves the Richards equation iteratively, so its output changes in small steps rather than smoothly; with a much smaller step the derivatives describe that numerical noise rather than the model. Keep the default unless you have checked that a smaller step gives the same derivatives.
- Fits run SWAP one run at a time. A `least_squares` iteration costs `k + 1` runs, so a fit of a few parameters takes some tens to a hundred runs (the example above: `nfev = 25` plus the runs for the derivatives, 35 s in all). `differential_evolution` takes far more.
- Keep the number of parameters small. Use a [sensitivity analysis](sensitivity-analysis.md) first to find the parameters the observations can see; a parameter the outputs do not respond to cannot be estimated and only slows the fit down.
- Other keyword arguments of `least_squares` can be passed through, for example `loss="soft_l1"` to reduce the influence of outliers, or `max_nfev` to limit the number of runs.

`fit` works with one model. Estimating parameters shared by several models (several soil columns or sites) is not yet supported.

## What to report

Report the parameters with their bounds and transforms, the observations used (period, frequency, weights), the method and its settings, the starting point, whether the optimizer converged, the estimates with their standard errors and correlations (and their limitations, above), the RMSE, and the pySWAP commit and SWAP version.
