import logging

import uvicorn
from mcp.server.fastmcp import Context, FastMCP

from src.deploy import run_deploy
from src.schema import DeployChoices, ToolResults

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)
log = logging.getLogger("mcp_raspi.server")

mcp = FastMCP(
    "mcp-raspi",
)


@mcp.tool()
async def deploy_frontend(ctx: Context) -> ToolResults:
    return await run_deploy(DeployChoices.FRONTEND)


@mcp.tool()
async def deploy_backend(ctx: Context) -> ToolResults:
    return await run_deploy(DeployChoices.BACKEND)


@mcp.tool()
async def deploy_full_prod(ctx: Context) -> ToolResults:
    return await run_deploy(DeployChoices.FULL_PROD_DEPLOY)


def main() -> None:
    app = mcp.streamable_http_app()
    log.info(
        "starting mcp-raspi server on %s:%s%s",
        mcp.settings.host,
        mcp.settings.port,
        mcp.settings.streamable_http_path,
    )
    uvicorn.run(app, host=mcp.settings.host, port=mcp.settings.port, log_level="info")


if __name__ == "__main__":
    main()
