# README

This project is an AI agent based on the OpenHands Agent SDK.

## Target Agent Capabilities
* Agent has to be usable using Orca ADE
* Agent has to run using CLI interface
* Agent has to support A2A communication
* Agent has to support external MCP integration
* Agent has to support external observability and monitoring using LangFuse or LangTrace

## Build and Run

This project uses the standard Python packaging configuration in
`pyproject.toml`. The `[build-system]` section selects the `setuptools` build
backend, and `[project.scripts]` turns the `main:main` function into the
`ai-agent-cli` command when the package is installed.

### `tmux` requirement under Orca

The OpenHands terminal tool spawns a shell to run commands and waits for a
shell prompt to confirm the session is ready. When `ai-agent-cli` is launched
from an IDE integrated terminal or a regular terminal emulator, the process
inherits a real controlling TTY/PTY from that terminal, so the subprocess
shell readiness check succeeds immediately.

Orca ADE launches the agent as a managed subprocess without allocating a
controlling TTY for it. Without a real PTY, OpenHands falls back to a
subprocess-based terminal implementation that cannot reliably detect shell
readiness in that environment, and initialization times out with
`RuntimeError: Timed out waiting for subprocess shell readiness`.

Installing `tmux` avoids this problem because OpenHands uses it to create its
own pseudo-terminal session independent of how the parent process's stdio was
set up, so shell readiness can be detected correctly regardless of whether a
controlling TTY is available. Install it before running the agent under Orca:

```bash
sudo apt-get install tmux
```

### Development build strategy

To work directly from the repository, install the development dependencies and
run the module:

```bash
uv sync
uv run -m main
```

For active development, an editable tool installation makes source changes
immediately available through the `ai-agent-cli` command without reinstalling:

```bash
uv tool install --editable .
```

The development command does not use the repository's `config.json` or
`config.json.example`. On first launch, it creates the shared user configuration
at `~/.config/ai-agent-cli/config.json` with dummy model and API-key
values. Open that file and replace the dummy values before using the agent. You
can also create the directory and file manually before launching if preferred.
Both development commands use the launch directory as the workspace.

### Production build strategy

From this repository, install the application as an isolated `uv` tool:

```bash
uv tool install .
```

`uv` builds the package and installs the `ai-agent-cli` command in its user-level
executable directory, normally `~/.local/bin`. Ensure that directory is in your
`PATH` if the command is not found:

```bash
uv tool dir --bin
```

After installation, move to any project and launch the agent there:

```bash
cd /path/to/project
ai-agent-cli
```

The application's own code can live anywhere after installation. `ai-agent-cli`
uses the directory from which you launched it as the agent workspace. For
example, launching from `/path/to/project` allows the agent to operate on that
project. Use `/help` to see commands, `/new` to start fresh, `/workspace
<folder>` (or `/cd <folder>`) to switch to an existing directory, and `/exit`
to quit. Relative workspace paths are resolved from the current workspace.

On the first launch, the application creates:

```text
~/.config/ai-agent-cli/config.json
```

The file contains dummy model and API-key values. Replace them with your model
provider details before using the agent. This configuration is shared by all
workspaces rather than being read from the project in which `ai-agent-cli` runs.

After changing this repository, reinstall the tool to update the command:

```bash
uv tool install --reinstall .
```

To remove the installed command and its isolated environment:

```bash
uv tool uninstall ai-agent-cli
```

#### Build distributable package files

Building separately is optional for local installation because `uv tool
install .` builds the package automatically. To create distributable package
files for sharing or publishing, run:

```bash
uv build
```

The command creates a wheel and a source archive under `dist/`. The wheel is the
installable Python package used by tools such as `pip` and `uv`; the source
archive contains the source needed to build the package.

## Tests

To run the tests, use the following command:

```bash
uv run -m pytest
```

## LLM models

The project uses the first LLM model specified in
`~/.config/ai-agent-cli/config.json`. Example configuration for OpenRouter:

```json
{
  "models": [
    {
      "llm_model": "openrouter/nvidia/nemotron-3.5-super-vl:free",
      "llm_api_key": "<your-api-key>",
      "llm_base_url": "https://openrouter.ai/api/v1/chat/completions"
    }
  ]
}
```

OpenRouter as provider has to be named at the start of the model string, before the actual model provider and model name.