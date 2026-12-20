import logging

from agent.open_hands_agent import OpenHandsAgent
from config.agent_config import AgentConfig

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
    

def main():
    with open("config.json") as f:
        agent_config = AgentConfig.model_validate_json(f.read())
        agent = OpenHandsAgent(agent_config.models[0])


if __name__ == "__main__":
    main()
