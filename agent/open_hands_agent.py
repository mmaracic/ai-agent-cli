from pathlib import Path

from openhands.sdk import LLM, Agent, Conversation, Tool
from openhands.tools.file_editor import FileEditorTool
from openhands.tools.task_tracker import TaskTrackerTool
from openhands.tools.terminal import TerminalTool

from config.agent_config import ModelConfig


class OpenHandsAgent:

    def __init__(self, model_config: ModelConfig):
        self.agent = self._create_agent(model_config)

    def _create_agent(self, model_config: ModelConfig) -> Agent:
        llm = LLM(
            model=model_config.llm_model,
            api_key=model_config.llm_api_key,
            base_url=model_config.llm_base_url,
        )

        return Agent(
            llm=llm,
            tools=[
                Tool(name=TerminalTool.name),
                Tool(name=FileEditorTool.name),
                Tool(name=TaskTrackerTool.name),
            ],
        )

    def build_conversation(self, cwd: Path) -> Conversation:
        return Conversation(agent=self.agent, workspace=cwd)
