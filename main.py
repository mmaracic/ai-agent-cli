import json
import logging
from pathlib import Path

from rich.console import Console

from agent.open_hands_agent import OpenHandsAgent
from cli.agent_cli import ConversationCli
from config.agent_config import AgentConfig

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CONFIG_PATH = Path.home() / ".config" / "ai-agent-cli" / "config.json"
DEFAULT_CONFIG = {
    "models": [
        {
            "llm_model": "openrouter/your-model-name",
            "llm_api_key": "replace-with-your-api-key",
            "llm_base_url": "https://openrouter.ai/api/v1/chat/completions",
        }
    ]
}


def ensure_config() -> Path:
    if not CONFIG_PATH.exists():
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, indent=2) + "\n")
        logger.warning("Created default configuration at %s", CONFIG_PATH)
        logger.warning("Replace the dummy model and API key before using the agent.")
    return CONFIG_PATH


def main() -> int:
    config_path = ensure_config()
    agent_config = AgentConfig.model_validate_json(config_path.read_text())
    agent = OpenHandsAgent(agent_config.models[0])

    return ConversationCli(
        agent,
        Path.cwd(),
        console=Console(),
    ).run()


if __name__ == "__main__":
    raise SystemExit(main())
