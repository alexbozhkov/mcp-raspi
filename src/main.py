import logging

import uvicorn
from mcp.server.fastmcp import Context, FastMCP

from src.config import settings
from src.schemas import DeployTargetChoices, SystemInfoResults, ToolResults
from src.tools.deploy import run_deploy
from src.resources.raspi_info import system_info

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)
log = logging.getLogger("mcp_raspi.server")

mcp = FastMCP(
    "mcp-raspi",
    host=settings.host,
    port=settings.port,
)


@mcp.tool()
async def deploy_frontend(ctx: Context) -> ToolResults:
    return await run_deploy(DeployTargetChoices.FRONTEND, ctx)


@mcp.tool()
async def deploy_backend(ctx: Context) -> ToolResults:
    return await run_deploy(DeployTargetChoices.BACKEND, ctx)


@mcp.tool()
async def deploy_full_prod(ctx: Context) -> ToolResults:
    return await run_deploy(DeployTargetChoices.FULL_PROD_DEPLOY, ctx)


@mcp.resource("resource://info")
async def get_system_info() -> SystemInfoResults:
    return await system_info()


def main() -> None:
    app = mcp.streamable_http_app()
    log.info("starting mcp-raspi server on %s:%s/mcp", settings.host, settings.port)
    uvicorn.run(app, host=settings.host, port=settings.port, log_level="info")


if __name__ == "__main__":
    main()
