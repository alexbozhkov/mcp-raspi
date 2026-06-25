import asyncio
import logging
from pathlib import Path

from mcp.server.fastmcp import Context

from src.config import settings
from src.schemas import DEPLOY_STEPS, DeployTargetChoices, ToolResults

log = logging.getLogger("mcp_raspi.deploy")

WORKDIR = Path(settings.project_path)
GIT_PULL = ["git", "pull", "origin", "main"]
GIT_REV_PARSE = ["git", "rev-parse", "HEAD"]


async def run_command(cmd: list[str], shell: bool = False) -> tuple[int, list[str]]:
    log.info("running: %s", " ".join(cmd))
    if shell:
        process = await asyncio.create_subprocess_shell(
            " ".join(cmd),
            cwd=str(WORKDIR),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
    else:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=str(WORKDIR),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
    lines: list[str] = []
    while True:
        line = await process.stdout.readline()  # type: ignore
        if not line:
            break
        decoded = line.decode().rstrip()
        lines.append(decoded)
        log.info(decoded)
    rc = await process.wait()
    log.info("exited with code %d: %s", rc, " ".join(cmd))
    return rc, lines


async def get_head() -> str:
    rc, lines = await run_command(GIT_REV_PARSE)
    if rc != 0 or not lines:
        return "unknown"
    return lines[0]


async def run_deploy(target: DeployTargetChoices, ctx: Context) -> ToolResults:
    steps = DEPLOY_STEPS[target]
    total = 1 + len(steps)

    await ctx.report_progress(0, total)
    await ctx.info("git pull origin main")

    head_before = await get_head()

    pull_rc, _ = await run_command(GIT_PULL)
    if pull_rc != 0:
        return ToolResults(
            target=target,
            success=False,
            stage="git_pull",
            exit_code=pull_rc,
            head_before=head_before,
            summary=f"git pull failed with exit code {pull_rc}",
        )

    head_after = await get_head()

    last_lines: list[str] = []
    last_step_name = steps[0].name
    for i, step in enumerate(steps):
        await ctx.report_progress(i + 1, total)
        await ctx.info(f"step {i + 1}/{len(steps)}: {step.name}")

        step_rc, step_lines = await run_command(step.cmd, shell=step.shell)
        last_lines = step_lines
        last_step_name = step.name
        if step_rc != 0:
            log_tail = step_lines[-settings.log_tail_lines :]
            summary = (
                f"git pull ok ({head_before[:7]} → {head_after[:7]}), "
                f"{step.name} failed with exit code {step_rc}"
            )
            return ToolResults(
                target=target,
                success=False,
                stage=step.name,
                exit_code=step_rc,
                head_before=head_before,
                head_after=head_after,
                make_target=step.name,
                log_tail=log_tail,
                summary=summary,
            )

    log_tail = last_lines[-settings.log_tail_lines :]
    if head_before != head_after:
        summary = (
            f"pulled main ({head_before[:7]} → {head_after[:7]}), "
            f"{last_step_name} succeeded"
        )
    else:
        summary = (
            f"no changes (already at {head_before[:7]}), {last_step_name} succeeded"
        )

    return ToolResults(
        target=target,
        success=True,
        stage="completed",
        exit_code=0,
        head_before=head_before,
        head_after=head_after,
        make_target=last_step_name,
        log_tail=log_tail,
        summary=summary,
    )
