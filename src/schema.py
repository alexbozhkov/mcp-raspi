from enum import StrEnum
from pydantic import BaseModel


class DeployTargetChoices(StrEnum):
    BACKEND = "backend"
    FRONTEND = "frontend"
    FULL_PROD_DEPLOY = "full_prod_deploy"


class ToolResults(BaseModel):
    success: bool = True
