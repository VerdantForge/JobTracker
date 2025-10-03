# JobUp EasyApply Form Mock

This mini project encapsulates a mock of the JobUp EasyApply web page form that we can use as a playground on which to test our bot.
The `example_form.mhtml` provides an example of what this page is supposed to look like. We try to emulate form control and validation behaviour along with file upload and finally submission.

The small mock runs a local server to which the bot can connect through its browser and navigate through the webpage.
The mock also provides an endpoint to retrieve the complete form fill values for validation.

## Quick Start

```bash
# Install dependencies
cd FormMocks/JobUpEasyApply
uv sync

# Start the server
uv run python app.py
```

The server will be available at: **http://127.0.0.1:5000**

For detailed usage instructions, see [USAGE.md](USAGE.md) or [QUICKSTART.md](QUICKSTART.md). 
