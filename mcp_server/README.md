# Curvature MCP Server

An MCP (Model Context Protocol) server that exposes curvature road analysis capabilities as tools for LLMs like Claude.

## What is MCP?

MCP (Model Context Protocol) is a standardized way for LLMs to interact with external tools and data sources. This server allows Claude and other LLMs to:

- Load and analyze curvature data
- Search for roads by curvature, length, surface, and name
- Get detailed information about specific roads
- Filter and sort road collections

## Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────────┐
│             │         │              │         │                 │
│   Claude    │ ◄─────► │  MCP Server  │ ◄─────► │  Curvature Data │
│   (LLM)     │  JSON   │  (tools.py)  │  Loads  │  (.msgpack)     │
│             │         │              │         │                 │
└─────────────┘         └──────────────┘         └─────────────────┘
```

## Available Tools

### 1. `load_curvature_data`
Load processed curvature data from a msgpack file.

**Parameters:**
- `file_path` (required): Absolute path to .msgpack file
- `data_id` (optional): Identifier for this dataset (default: "default")

**Example:**
```json
{
  "file_path": "/tmp/vermont-latest.msgpack",
  "data_id": "vermont"
}
```

### 2. `search_roads`
Search for roads matching specific criteria.

**Parameters:**
- `data_id` (optional): Dataset to search (default: "default")
- `min_curvature` (optional): Minimum curvature score (default: 0)
- `max_curvature` (optional): Maximum curvature score (default: 999999)
- `min_length_km` (optional): Minimum road length in km (default: 0)
- `surface` (optional): Filter by surface type
- `name_contains` (optional): Filter by name (case-insensitive)
- `limit` (optional): Max results to return (default: 20)

**Example:**
```json
{
  "data_id": "vermont",
  "min_curvature": 500,
  "min_length_km": 10,
  "limit": 5
}
```

### 3. `get_road_details`
Get detailed information about a specific road.

**Parameters:**
- `data_id` (optional): Dataset to search (default: "default")
- `road_id` (optional): Road collection ID
- `name` (optional): Road name (alternative to road_id)

**Example:**
```json
{
  "data_id": "vermont",
  "name": "Vermont Route 100"
}
```

### 4. `list_loaded_datasets`
List all currently loaded curvature datasets.

**Parameters:** None

## Installation

### 1. Install Dependencies

```bash
cd /Users/georgesmith-sweeper/Documents/Programming/curvature

# Dependencies are already in mcp_server/venv
# If you need to recreate:
python3 -m venv mcp_server/venv
mcp_server/venv/bin/pip install -r mcp_server/requirements.txt
mcp_server/venv/bin/pip install osmium  # For processing OSM data
```

### 2. Configure Claude Code

The MCP server is already configured in `.claude/mcp.json`. Claude Code will automatically discover and load it.

### 3. Prepare Data

Process OSM data to create msgpack files:

```bash
# Download OSM data
curl -L -o /tmp/vermont-latest.osm.pbf https://download.geofabrik.de/north-america/us/vermont-latest.osm.pbf

# Process through curvature pipeline
mcp_server/venv/bin/python bin/curvature-collect /tmp/vermont-latest.osm.pbf | \
  mcp_server/venv/bin/python bin/curvature-pp add_segments | \
  mcp_server/venv/bin/python bin/curvature-pp add_segment_length_and_radius | \
  mcp_server/venv/bin/python bin/curvature-pp add_segment_curvature | \
  mcp_server/venv/bin/python bin/curvature-pp roll_up_curvature | \
  mcp_server/venv/bin/python bin/curvature-pp roll_up_length > /tmp/vermont-latest.msgpack
```

## Usage with Claude

Once configured, you can ask Claude to use the curvature tools:

**Example prompts:**

> "Load the Vermont curvature data from /tmp/vermont-latest.msgpack"

> "Find the top 10 curviest roads in Vermont with at least 15km length"

> "Search for paved roads with curvature between 500 and 1000"

> "Get details about Vermont Route 100"

Claude will automatically call the appropriate MCP tools to answer your questions.

## Testing

Test the tools locally without Claude:

```bash
# Test with Vermont data
PYTHONPATH=. mcp_server/venv/bin/python mcp_server/test_tools.py /tmp/vermont-latest.msgpack

# Test without data (basic functionality)
PYTHONPATH=. mcp_server/venv/bin/python mcp_server/test_tools.py
```

## Development

### Project Structure

```
mcp_server/
├── __init__.py          # Package init
├── server.py            # Main MCP server (stdio transport)
├── tools.py             # Tool definitions and implementations
├── test_tools.py        # Local testing script
├── requirements.txt     # Dependencies
├── venv/               # Virtual environment
└── README.md           # This file
```

### Adding New Tools

1. Create a new tool class in `tools.py` inheriting from `CurvatureTool`
2. Implement `_execute_sync()` method
3. Define name, description, and JSON schema
4. Add to `ALL_TOOLS` list
5. Test with `test_tools.py`

**Example:**

```python
class MyNewTool(CurvatureTool):
    def __init__(self):
        super().__init__(
            name="my_tool",
            description="What this tool does",
            input_schema={
                "type": "object",
                "properties": {
                    "param1": {
                        "type": "string",
                        "description": "Parameter description"
                    }
                },
                "required": ["param1"]
            }
        )

    def _execute_sync(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        param1 = arguments.get("param1")
        # Your logic here
        return {"status": "success", "result": "..."}

# Add to ALL_TOOLS
my_new_tool = MyNewTool()
ALL_TOOLS.append(my_new_tool)
```

## Troubleshooting

### "Dataset not loaded" error
Make sure to call `load_curvature_data` first before searching or querying roads.

### "No module named 'mcp_server'" error
Ensure PYTHONPATH is set correctly:
```bash
export PYTHONPATH=/Users/georgesmith-sweeper/Documents/Programming/curvature
```

### Server not appearing in Claude Code
1. Check `.claude/mcp.json` exists and is valid JSON
2. Restart Claude Code
3. Check logs in Claude Code settings

### OSM processing fails
Make sure osmium is installed:
```bash
mcp_server/venv/bin/pip install osmium
```

## Data Sources

- **OpenStreetMap**: Download regional extracts from [Geofabrik](https://download.geofabrik.de/)
- **US States**: https://download.geofabrik.de/north-america/us.html
- **Other Regions**: Browse https://download.geofabrik.de/ for worldwide coverage

## Performance

- **Loading data**: Varies by file size (Vermont: ~317MB msgpack, loads in seconds)
- **Search performance**: Very fast (in-memory filtering of 134K+ collections)
- **Memory usage**: Scales with dataset size (~500MB RAM for Vermont)

## License

This MCP server follows the same license as the curvature project.

## Contributing

Contributions welcome! Please test thoroughly and follow the existing code style.

## Links

- **Curvature Project**: https://github.com/adamfranco/curvature
- **MCP Documentation**: https://docs.claude.ai/mcp
- **OpenStreetMap**: https://www.openstreetmap.org/
