from enum import StrEnum
from typing import NamedTuple, Optional
from pydantic import BaseModel, Field

from src.config import settings


class DeployTargetChoices(StrEnum):
    BACKEND = "backend"
    FRONTEND = "frontend"
    FULL_PROD_DEPLOY = "full_prod_deploy"


class ToolResults(BaseModel):
    target: DeployTargetChoices
    success: bool
    stage: str
    exit_code: int
    head_before: str | None = None
    head_after: str | None = None
    make_target: str | None = None
    log_tail: list[str] = Field(default_factory=list)
    summary: str


class Step(NamedTuple):
    name: str
    cmd: list[str]
    shell: bool = False


DEPLOY_STEPS: dict[DeployTargetChoices, list[Step]] = {
    DeployTargetChoices.FULL_PROD_DEPLOY: [
        Step("deploy-prod", ["make", "-C", "k8s", "deploy-prod"]),
    ],
    DeployTargetChoices.BACKEND: [
        Step(
            "build",
            [
                "docker",
                "build",
                "--no-cache",
                "-t",
                settings.backend_image,
                "-t",
                settings.backend_image_remote,
                "backend",
            ],
        ),
        Step(
            "k3s_import",
            [
                f"docker save {settings.backend_image} {settings.backend_image_remote} | sudo k3s ctr images import -"
            ],
            shell=True,
        ),
        Step(
            "rollout_restart",
            [
                "kubectl",
                "-n",
                settings.namespace,
                "rollout",
                "restart",
                "deployment/backend",
            ],
        ),
        Step(
            "rollout_status",
            [
                "kubectl",
                "-n",
                settings.namespace,
                "rollout",
                "status",
                "deployment/backend",
                f"--timeout={settings.rollout_timeout}s",
            ],
        ),
    ],
    DeployTargetChoices.FRONTEND: [
        Step(
            "build",
            [
                "docker",
                "build",
                "--no-cache",
                "-t",
                settings.frontend_image,
                "-t",
                settings.frontend_image_remote,
                "frontend",
            ],
        ),
        Step(
            "k3s_import",
            [
                f"docker save {settings.frontend_image} {settings.frontend_image_remote} | sudo k3s ctr images import -"
            ],
            shell=True,
        ),
        Step(
            "rollout_restart",
            [
                "kubectl",
                "-n",
                settings.namespace,
                "rollout",
                "restart",
                "deployment/frontend",
            ],
        ),
        Step(
            "rollout_status",
            [
                "kubectl",
                "-n",
                settings.namespace,
                "rollout",
                "status",
                "deployment/frontend",
                f"--timeout={settings.rollout_timeout}s",
            ],
        ),
    ],
}


class SystemInfoResults(BaseModel):
    used_disk_gb: float
    free_disk_gb: float
    used_ram_gb: float
    free_ram_gb: float
    temperature_c: Optional[float] = None
    temperature_sensor: Optional[str] = None
