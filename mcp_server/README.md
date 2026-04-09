<<<<<<< HEAD
# Aletheia MCP Server

Run `mcp_server/server.py` to expose the Aletheia agent engine to Cursor or Claude Desktop.

## Cursor / Claude Desktop Integration

Add this to your `claude_desktop_config.json`:
=======
# Research Agent MCP Server

This directory contains the FastMCP server implementation that exposes the LangGraph Multi-Agent Research System to MCP clients.

## How to use with Claude Desktop

1. Make sure you have installed the project dependencies and that the `.env` file exists with your `GROQ_API_KEY`.
2. Open your `claude_desktop_config.json` file:
   - **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
3. Add the following configuration to the `mcpServers` object, replacing `<ABSOLUTE_PATH_TO_PROJECT>` with the actual absolute path to your project folder (e.g., `C:\Users\Ayush Kumar Poddar\Desktop\Projects`):
>>>>>>> 0fb448ea (Research Agent)

```json
{
  "mcpServers": {
<<<<<<< HEAD
    "aletheia": {
      "command": "python",
      "args": ["mcp_server/server.py"]
=======
    "research_agent": {
      "command": "python",
      "args": [
        "-m",
        "fastmcp",
        "run",
        "<ABSOLUTE_PATH_TO_PROJECT>/mcp_server/server.py",
        "--name",
        "ResearchAgent"
      ],
      "env": {
        "PYTHONPATH": "<ABSOLUTE_PATH_TO_PROJECT>",
        "GROQ_API_KEY": "your_groq_api_key_from_env"
      }
>>>>>>> 0fb448ea (Research Agent)
    }
  }
}
```

<<<<<<< HEAD
The system will connect and learn to invoke `search_and_analyze` directly upon complex research prompts!
=======
4. Restart Claude Desktop.
5. You can now use tools like `search_and_analyze` directly in Claude!

## How to use with Cursor

1. Open Cursor Settings -> Features -> MCP
2. Add a new MCP server.
3. Select type `command`
4. Set the command to: `python -m fastmcp run mcp_server/server.py --name ResearchAgent` (make sure your terminal environment is activated where the dependencies are installed and the current working directory is the project root).
>>>>>>> 0fb448ea (Research Agent)
