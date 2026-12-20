from pydantic import BaseModel


class ModelConfig(BaseModel):
    llm_model: str
    llm_api_key: str
    llm_base_url: str | None = None


class AgentConfig(BaseModel):
    models: list[ModelConfig]
