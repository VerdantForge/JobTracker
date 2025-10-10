# JobApplier Bot

An automated job application bot built with Python and browser automation capabilities.

## Prerequisites

Make sure you have [uv](https://github.com/astral-sh/uv) installed. If you don't have it yet, install it with:

```bash
# On Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Installation

To install the project dependencies using [uv](https://github.com/astral-sh/uv):

```bash
# Install dependencies (creates virtual environment automatically)
uv sync

# Alternatively, if you want to install in development mode
uv sync --dev
```

## Usage

### Running the Bot

```bash
# Run the main application
uv run main.py

# Or activate the virtual environment and run directly
uv shell
python main.py
```

### Development Commands

```bash
# Add a new dependency
uv add <package-name>

# Add a development dependency
uv add --dev <package-name>

# Remove a dependency
uv remove <package-name>

# Update all dependencies
uv sync --upgrade

# Run with specific Python version
uv run --python 3.13 main.py
```

## Project Structure

- `main.py` - Entry point for the job application bot
- `pyproject.toml` - Project configuration and dependencies
- `uv.lock` - Lock file ensuring reproducible builds
- `README.md` - This file

## Dependencies

The project uses:
- `browser-use` - For browser automation capabilities

## Development

This project uses UV for dependency management, which provides:
- Fast dependency resolution
- Automatic virtual environment management
- Reproducible builds with lock files
- Python version management

# TODO

