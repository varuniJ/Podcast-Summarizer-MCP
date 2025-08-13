# mcp_client.py
import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

async def main():
    async with stdio_client(server=StdioServerParameters(
        command="python", 
        args=["podcast_mcp_server.py"]
    )) as (read, write):
        async with ClientSession(read, write) as session:
            print("🔗 Connected to Podcast MCP Server.")

            # ✅ Check tools available
            tools = await session.list_tools()
            print("[CLIENT] Available tools:", [name for name, _ in tools])

            while True:
                url = input("\n🎧 Enter YouTube URL to summarize (or 'quit'): ").strip()
                if url.lower() in ["quit", "exit", "q"]:
                    break

                print("[CLIENT] Calling summarize_podcast...")
                result = await session.call_tool("summarize_podcast", {"url": url})
                print("[CLIENT] Tool finished.")

                if result.content:
                    for c in result.content:
                        if hasattr(c, "type") and c.type == "text":
                            print(c.text)
                        elif isinstance(c, str):
                            print(c)
                else:
                    print("❌ No result returned from tool")

if __name__ == "__main__":
    asyncio.run(main())
