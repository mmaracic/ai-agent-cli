import logging
from pathlib import Path

from rich.console import Console

from agent.open_hands_agent import OpenHandsAgent
from cli.agent_cli import ConversationCli
from config.agent_config import AgentConfig

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main() -> int:
    with open("config.json") as f:
        agent_config = AgentConfig.model_validate_json(f.read())
        agent = OpenHandsAgent(agent_config.models[0])

    return ConversationCli(
        agent,
        Path.cwd(),
        console=Console(),
    ).run()


if __name__ == "__main__":
    raise SystemExit(main())
