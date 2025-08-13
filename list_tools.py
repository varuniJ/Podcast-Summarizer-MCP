import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

async def main():
    async with stdio_client(server=StdioServerParameters(command="python", args=["podcast_mcp_server.py"])) as (read, write):
        async with ClientSession(read, write) as session:
            tools = await session.list_tools()
            print("\n=== Tools registered on server ===")
            for name, tool in tools:
                print(f"- {name} | {getattr(tool, 'description', '')}")
            print("==================================\n")

asyncio.run(main())
