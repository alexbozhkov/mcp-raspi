from asyncio import sleep

from src.schema import DeployChoices, ToolResults


async def run_deploy(target: DeployChoices) -> ToolResults:
    if target == DeployChoices.BACKEND:
        print("DEPLOYING TO BACKEND")
        await sleep(2)
    elif target == DeployChoices.FRONTEND:
        print("DEPLOYING TO FRONTEND")
        await sleep(2)
    else:
        print("DEPLOYING FULL PROD")
        await sleep(2)

    return ToolResults()
