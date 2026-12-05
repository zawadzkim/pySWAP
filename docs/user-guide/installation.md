# Installation

This page covers installing pySWAP and running a SWAP test case. To build a first model of your own, continue with [Getting started](getting-started.ipynb).

## Install with pixi (recommended)

We recommend [pixi](https://pixi.sh) for managing the environment of a modelling project: it records the exact versions in a lock file, so the project can be re-created on another machine. Install pixi first:

**Linux/macOS:**
```bash
curl -fsSL https://pixi.sh/install.sh | bash
```

**Windows:**
```powershell
iwr -useb https://pixi.sh/install.ps1 | iex
```

Then create a project and add pySWAP to it:

```bash
pixi init my-project
cd my-project
pixi add "python>=3.11"
pixi add --pypi pyswap
```

Add whatever else the project needs in the same way, e.g. `pixi add jupyterlab` or `pixi add --pypi "pyswap[knmi]"` for an [optional extra](#optional-extras). Run commands in the environment with `pixi run <command>` or open a shell in it with `pixi shell`.

### Run a test case

Run the Hupselbrook test case to check the installation. pySWAP downloads the SWAP executable for your platform the first time a model runs:

```shell
$ pixi run python -c "from pyswap import testcase; print(testcase.get('hupselbrook').run().yearly_summary)"
Downloading SWAP 4.2.0 for linux...
Installing to: /home/user/my-project/.pixi/envs/default/lib/python3.13/site-packages/pyswap/libs/swap
Downloading from: https://github.com/SWAP-model/SWAP/releases/download/v4.2.0/swap4.2.0-linux
Downloading  [####################################]  100%
✓ SWAP 4.2.0 successfully installed!
Executable path: /home/user/my-project/.pixi/envs/default/lib/python3.13/site-packages/pyswap/libs/swap/swap420
Updated version info file.
             RAIN  IRRIG   INTERC  RUNOFF      EPOT      EACT  DRAINAGE  QBOTTOM         GWL      TPOT      TACT    DSTOR
DATETIME
2002-12-31  84.18    0.5  3.74188     0.0  33.10679  16.68715  22.11357      0.0 -1107.65824  38.71198  38.17328  3.96418
2003-12-31  71.98    0.0  2.05788     0.0  35.99241  17.17961  26.44815      0.0 -1154.37603  29.41787  29.21504 -2.92064
2004-12-31  80.55    0.0  4.91521     0.0  29.89227  17.88916  24.76607      0.0 -1036.76085  32.57266  32.56927  0.41030
```

To install SWAP ahead of the first run instead, for example in a container image or on an HPC login node without internet access on the compute nodes, use the `pyswap` command: `pyswap get-swap`, then `pyswap check-swap`. See the [CLI Reference](cli.md).

## Install with pip

pySWAP can also be installed with pip, preferably into a separate virtual environment.

```sh
pip install pyswap
```

### Optional extras

Some features rely on packages that are not needed to build and run a model, and are installed only on request:

| Extra | Install | Enables |
|-------|---------|---------|
| `knmi` | `pip install "pyswap[knmi]"` | `metfile_from_knmi`: weather data from the Dutch KNMI service |
| `gis` | `pip install "pyswap[gis]"` | `Location.to_crs`, `Location.point` and coordinate systems other than EPSG:4326 (pyproj, shapely). Plain latitude, longitude and altitude need no extra. |
| `db` | `pip install "pyswap[db]"` | `pyswap.db.HDF5`: storing models and results in one HDF5 file (h5py) |

Calling a feature without its extra raises an `ImportError` that names the extra to install. The pixi environments of the repository (`test`, `dev`, `docs`, `full`) include all extras.

### Run a test case

After installation, you can test if everthing is OK by running a testcase:

```py
pyswap-py3.11vscode ➜ /workspaces/pySWAP (dev) $ python
Python 3.11.11 (main, Dec  4 2024, 20:36:16) [GCC 10.2.1 20210110] on linux
Type "help", "copyright", "credits" or "license" for more information.
>>> from pyswap import testcase
>>> hupselbrook = testcase.get("hupselbrook")
>>> result = hupselbrook.run()
Warning from module Readswap : simulation with additonal Ksat value (Ksatexm)
>>> result.yearly_summary
             RAIN  IRRIG   INTERC  RUNOFF      EPOT      EACT  DRAINAGE  QBOTTOM         GWL      TPOT      TACT    DSTOR
DATETIME
2002-12-31  84.18    0.5  3.74188     0.0  33.10679  16.68715  22.11357      0.0 -1107.65824  38.71198  38.17328  3.96418
2003-12-31  71.98    0.0  2.05788     0.0  35.99241  17.17961  26.44815      0.0 -1154.37603  29.41787  29.21504 -2.92064
2004-12-31  80.55    0.0  4.91521     0.0  29.89227  17.88916  24.76607      0.0 -1036.76085  32.57266  32.56927  0.41030
```

## Developing pySWAP itself

The steps on this page set up a project that *uses* pySWAP. To work on pySWAP, run its test suite or the tutorials from a clone, clone the repository with its submodule (`git clone --recurse-submodules https://github.com/zawadzkim/pySWAP.git`; without it, the bundled WOFOST crop parameters in `pyswap/libs/WOFOST_crop_parameters` are missing) and use its development environment: `pixi install -e dev` and then `pixi run -e dev test`. The default environment of the repository has no test tools, so `pixi run test` without `-e dev` does not work. A conda `environment.yml` with all dependencies is provided as an alternative; see [Development environment and tasks](../contributing/makefile.md).
