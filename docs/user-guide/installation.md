# Installation

This page covers installing pySWAP and running a SWAP test case. To build a first model of your own, continue with [Getting started](getting-started.ipynb).

## (Recommended) Start your project with pixi and pyswap CLI tool

We highly recommend using pixi as your dependency management system. Installation is very easy, just follow the installation steps:

### If you don't have Pixi installed yet

**Linux/macOS:**
```bash
curl -fsSL https://pixi.sh/install.sh | bash
```

**Windows:**
```powershell
iwr -useb https://pixi.sh/install.ps1 | iex
```

Or visit [pixi.sh](https://pixi.sh) for more installation options.

### Install pySWAP in your base virtual environment

```shell
pip install pyswap
```

### Run `pyswap init`

pySWAP provides an `init` method to scaffold your project with a well-organized structure and modern dependency management.

```bash
pyswap init
```

### CLI init Options

```bash
# Create with specific components
pyswap init --script          # Include Python script instead of notebook
pyswap init --notebook        # Include Jupyter notebook (default)

# Disable pixi (use traditional pip/conda)
pyswap init --no-pixi
```

This will prompt you for some project details and create a complete project structure with a pixi.toml configuration, initialized git gepo and README.

```text
your-project/
├── .git/                   # Git repository
├── .gitignore              # Git ignore rules
├── pixi.toml               # Pixi dependency management
├── README.md               # Project documentation with setup instructions  
├── __init__.py
├── data/                   # Data storage
├── models/                 # Your SWAP models
│   ├── __init__.py
│   └── main.ipynb         # Main notebook to get started
├── scripts/               # Helper scripts
│   └── __init__.py
└── tests/                 # Tests, run with pixi run test
    └── test_swap.py       # Starter test: checks that SWAP runs
```

### Environment setup with Pixi

Enter the generated project directory and run 

```bash
# Install dependencies
pixi install
```

That command will install a virtual environment located in .pixi folder. to enter the environemnt, run

```bash
user@user-Workstation:~/Code/pySWAP$ pixi shell

(pyswap) user@user-Workstation:~/Code/pySWAP$
```

### Test installation
To star with, you have to obtain the SWAP executable. Then check the installation.

```bash
(pyswap) user@user-Workstation:~/Code/pySWAP$ pyswap get-swap
(pyswap) user@user-Workstation:~/Code/pySWAP$ pyswap check-swap
```

Some other commands you can try out of the box:

```bash
# Start Jupyter Lab
pixi run jupyter

# Run tests  
pixi run test

# Run Hupselbrook testcase
pixi run testcase
```

### Install additional dependencies and add tasks
Check out pixi documentation to learn how to:

- install dependencies, e.g.,

```shell
pixi add geopandas
```

- add tasks (reusable workflows normally typed in the terminal)

```shell
user@user-Workstation:~/Code/pySWAP/test$ pixi task add greet "echo 'Welcome to your pySWAP project'"
✔ Added task `greet`: echo 'Welcome to your pySWAP project'
user@user-Workstation:~/Code/pySWAP/test$ pixi run greet
✨ Pixi task (greet): echo 'Welcome to your pySWAP project'                                                                                                                               
Welcome to your pySWAP project
```

More complex tasks you can define directly in the `pixi.toml` file under `[tasks]`

### Run a test case
Once the environment is installed, you can run a test to see if everything is working correctly. Note that SWAP executable was not detected and was automatically installed.

```shell
user@user-Workstation:~/Code/pySWAP/proj$ pixi run testcase
✨ Pixi task (testcase): python -c "from pyswap import testcase; hupselbrook = testcase.get('hupselbrook'); result = hupselbrook.run(); print('Test completed successfully!'); print(result.yearly_summary)"                                                                                                                                                                                                  
Downloading SWAP 4.2.0 for linux...
Installing to: /home/user/Code/pySWAP/proj/.pixi/envs/default/lib/python3.13/site-packages/pyswap/libs/swap
Downloading from: https://github.com/SWAP-model/SWAP/releases/download/v4.2.0/swap4.2.0-linux
Downloading  [####################################]  100%
✓ SWAP 4.2.0 successfully installed!
Executable path: /home/user/Code/pySWAP/proj/.pixi/envs/default/lib/python3.13/site-packages/pyswap/libs/swap/swap420
Updated version info file.
Test completed successfully!
             RAIN  IRRIG   INTERC  RUNOFF      EPOT      EACT  DRAINAGE  QBOTTOM         GWL      TPOT      TACT    DSTOR
DATETIME                                                                                                                 
2002-12-31  84.18    0.5  3.74188     0.0  33.10679  16.68715  22.11357      0.0 -1107.65824  38.71198  38.17328  3.96418
2003-12-31  71.98    0.0  2.05788     0.0  35.99241  17.17961  26.44815      0.0 -1154.37603  29.41787  29.21504 -2.92064
2004-12-31  80.55    0.0  4.91521     0.0  29.89227  17.88916  24.76607      0.0 -1036.76085  32.57266  32.56927  0.41030
```

For detailed information about all CLI commands and options, see the [CLI Reference](cli.md).

## Developing pySWAP itself

The steps above set up a project that *uses* pySWAP. To work on pySWAP, run its test suite or the tutorials from a clone, clone the repository with its submodule (`git clone --recurse-submodules https://github.com/zawadzkim/pySWAP.git`; without it, the bundled WOFOST crop parameters in `pyswap/libs/WOFOST_crop_parameters` are missing) and use its development environment: `pixi install -e dev` and then `pixi run -e dev test`. The default environment of the repository has no test tools, so `pixi run test` without `-e dev` does not work. A conda `environment.yml` with all dependencies is provided as an alternative; see [Development environment and tasks](../contributing/makefile.md).

## Install manually and and start from scratch

pySWAP can be simply installed through pip. Creation of a separate virtual environment is recommended.

```sh
pip install pyswap
```

### Optional extras

Some features rely on packages that are not needed to build and run a model, and are installed only on request:

| Extra | Install | Enables |
|-------|---------|---------|
| `knmi` | `pip install "pyswap[knmi]"` | `metfile_from_knmi`: weather data from the Dutch KNMI service |
| `gis` | `pip install "pyswap[gis]"` | `Location.to_crs`, `Location.point` and coordinate systems other than EPSG:4326 (pyproj, shapely). Plain latitude, longitude and altitude need no extra. |
| `sa` | `pip install "pyswap[sa]"` | [Sensitivity analysis](sensitivity-analysis.md): `run_morris`, `run_sobol` (SALib) |
| `pe` | `pip install "pyswap[pe]"` | [Parameter estimation](parameter-estimation.md): `fit` (scipy) |

Calling a feature without its extra raises an `ImportError` that names the extra to install. The pixi environments of the repository (`test`, `dev`, `docs`, `test-legacy`, `full`) include all extras.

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

