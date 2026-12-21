# README

This project is an AI agent based on the OpenHands Agent SDK.

## Target Agent Capabilities
* Agent has to be usable using Orca ADE
* Agent has to run using CLI interface
* Agent has to support A2A communication
* Agent has to support external MCP integration
* Agent has to support external observability and monitoring using LangFuse or LangTrace

## Build and Run

To build and run the project, follow these steps:

1. Install the required dependencies:

```bash
uv sync
```

2. Copy the example configuration and provide a model and API key:

```bash
cp config.json.example config.json
```

3. Run the AI agent from the directory it should work in:

```bash
uv run -m main
```

The CLI starts an interactive, multi-turn conversation using the first model in
`config.json` and the current directory as its workspace. Use `/help` to see
commands, `/new` to start fresh, `/workspace <folder>` (or `/cd <folder>`) to
switch to an existing directory, and `/exit` to quit. Relative workspace paths
are resolved from the current workspace.

## Tests

To run the tests, use the following command:

```bash
uv run -m pytest
```

## LLM models

The project uses the LLM model specified in `config.json`. The example configuration for openrouter:

```json
{
  "models": [
    {
      "llm_model": "openrouter/nvidia/nemotron-3.5-super-vl:free",
      "llm_api_key": "<your-api-key>",
      "llm_base_url": "https://openrouter.ai/api/v1/chat/completions"
    }
  ]
}```

OpenRouter as provider has to be named at the start of the model string, before the actual model provider and model name.