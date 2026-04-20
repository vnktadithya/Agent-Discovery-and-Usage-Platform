from pydantic import BaseModel, Field


class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Unique agent name")
    description: str = Field(..., min_length=1, description="What this agent does")
    endpoint: str = Field(..., min_length=1, description="Agent service URL")


class Agent(AgentCreate):
    tags: list[str] = []


class UsageLog(BaseModel):
    caller: str = Field(..., min_length=1)
    target: str = Field(..., min_length=1)
    units: int = Field(..., gt=0)
    request_id: str = Field(..., min_length=1)
