# CLI Reference

pySWAP installs a `pyswap` command that manages the SWAP executable: it downloads, installs, checks and removes it, much as FloPy's `get-modflow` does for MODFLOW. You do not need it to use pySWAP, because a model downloads SWAP the first time it runs. It is useful when SWAP has to be in place before the first run, for example when building a container image or on an HPC cluster whose compute nodes have no internet access. Each command calls a function in `pyswap.utils.executables` (`get_swap`, `upload_swap`, `check_swap`, `remove_swap`, `show_info`), so the same steps can also be run from Python.

## Installation

The CLI is automatically available after installing pySWAP:

```bash
pip install pyswap
```

## Commands

### `pyswap get-swap` - Download SWAP Executable

Downloads and installs the SWAP executable for your platform.

```bash
pyswap get-swap [OPTIONS]
```

**Options:**
- `-v, --version TEXT`: SWAP version to download (default: "4.2.0")
- `-f, --force`: Force re-download even if executable exists
- `--verbose/--quiet`: Enable/disable verbose output (default: verbose)

**Examples:**

```bash
# Download latest SWAP version
pyswap get-swap

# Download specific version
pyswap get-swap --version 4.1.0

# Force re-download
pyswap get-swap --force

# Quiet download
pyswap get-swap --quiet
```

### `pyswap upload-swap` - Install Local SWAP Executable

Install a SWAP executable from a local file.

```bash
pyswap upload-swap FILE_PATH VERSION [OPTIONS]
```

**Arguments:**
- `FILE_PATH`: Path to the SWAP executable file to install
- `VERSION`: Version identifier for the uploaded executable

**Options:**
- `-f, --force`: Force replace existing executable
- `--verbose/--quiet`: Enable/disable verbose output (default: verbose)

**Examples:**

```bash
# Install local SWAP executable
pyswap upload-swap ./my-swap-executable 4.2.1

# Force replace existing version
pyswap upload-swap ./swap-custom 4.2.1 --force
```

### `pyswap check-swap` - Check SWAP Status

Verify if SWAP executable is available and working.

```bash
pyswap check-swap [OPTIONS]
```

**Options:**
- `--verbose/--quiet`: Enable/disable verbose output (default: verbose)

**Examples:**

```bash
# Check SWAP status
pyswap check-swap

# Quiet check (exit code only)
pyswap check-swap --quiet
```

### `pyswap remove-swap` - Remove SWAP Executable

Remove the installed SWAP executable.

```bash
pyswap remove-swap [OPTIONS]
```

**Options:**
- `--verbose/--quiet`: Enable/disable verbose output (default: verbose)

**Examples:**

```bash
# Remove SWAP executable
pyswap remove-swap

# Quiet removal
pyswap remove-swap --quiet
```

### `pyswap info` - Display System Information

Show information about pySWAP and SWAP setup.

```bash
pyswap info
```

## Workflow Examples

### Managing Multiple SWAP Versions

```bash
# Check current SWAP status
pyswap info

# Download specific version
pyswap get-swap --version 4.1.0

# Upload custom compiled version
pyswap upload-swap ./my-custom-swap 4.2.1-custom

# Switch back to official version
pyswap get-swap --version 4.2.0 --force

# Remove SWAP when done
pyswap remove-swap
```

## Troubleshooting

### Common Issues

**SWAP executable not found:**
```bash
pyswap check-swap
pyswap get-swap
```

### Getting Help

```bash
# Show general help
pyswap --help

# Show help for specific command
pyswap get-swap --help

# Show version information
pyswap info
```