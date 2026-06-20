import asyncio
from pathlib import Path

from src.config import settings
from src.schema import DeployTargetChoices, ToolResults

WORKDIR = Path(settings.project_path)
PULL_ORIGIN_MAIN = ["git", "pull", "origin", "main"]
FULL_PROD_DEPLOY: list = ["make", "-C", "k8s", "help"]


async def run_command(cmd):
    print(f"\n>>> Running: {' '.join(cmd)}")

    process = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=str(WORKDIR),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )

    while True:
        line = await process.stdout.readline()  # type: ignore
        if not line:
            break
        print(line.decode().rstrip())

    rc = await process.wait()
    if rc != 0:
        raise RuntimeError(f"Command {' '.join(cmd)} failed with exit code {rc}")


async def _deploy_backend():
    pass


async def _deploy_frontend():
    pass


async def _deploy_full_prod():
    await run_command(FULL_PROD_DEPLOY)


async def run_deploy(target: DeployTargetChoices) -> ToolResults:

    await run_command(PULL_ORIGIN_MAIN)

    if target == DeployTargetChoices.BACKEND:
        await _deploy_backend()
    elif target == DeployTargetChoices.FRONTEND:
        await _deploy_frontend()
    else:
        await _deploy_full_prod()

    return ToolResults()
