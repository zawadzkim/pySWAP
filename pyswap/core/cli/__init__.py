"""Command-line interface for pySWAP.

The `pyswap` command manages the SWAP executable, much as FloPy's `get-modflow` does for MODFLOW. It is
useful where SWAP is installed ahead of a run, such as an HPC job or a container image; `Model.run()`
downloads SWAP on first use without it.

Example:

    ```cmd
    pyswap get-swap      # download and install the SWAP executable
    pyswap check-swap    # check that SWAP is installed and runs
    pyswap upload-swap /path/to/swap 4.2.0   # install a local build instead
    pyswap remove-swap   # remove the installed executable
    pyswap info          # show pySWAP and SWAP setup information
    ```
"""
