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

2. Run the AI agent:

```bash
uv run -m main
```