# Curvature MCP Server

> **MCP server that exposes [curvature](https://github.com/adamfranco/curvature) road analysis as tools for LLMs**

An MCP (Model Context Protocol) server that makes the curvature road analysis project available as tools for LLMs like Claude. Search for the curviest, most twisty roads for motorcyclists and driving enthusiasts using natural language.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## 🏍️ What is This?

This MCP server allows Claude and other LLMs to analyze road curvature data from OpenStreetMap. Ask questions like:

- *"Find the top 10 curviest roads in Vermont with at least 15km length"*
- *"Search for paved mountain roads with curvature between 500 and 1000"*
- *"Get detailed information about Vermont Route 100"*

Claude will use the MCP tools to load data, search roads, and provide detailed analysis.

## 🎯 Features

- **Load curvature data** from processed msgpack files
- **Search roads** by curvature score, length, surface type, and name
- **Get detailed road info** including segments, coordinates, and metrics
- **List loaded datasets** to track what data is available
- **Full async support** with proper error handling
- **Easy integration** with Claude Code and Claude API

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- [Curvature](https://github.com/adamfranco/curvature) library for processing OSM data
- Claude Code CLI or Claude API access

### Installation

1. **Clone this repository:**

```bash
cd ~/Documents/Programming
git clone https://github.com/GeorgeSmith-Sweeper/curvature-mcp.git
cd curvature-mcp
```

2. **Set up virtual environment and install dependencies:**

```bash
python3 -m venv mcp_server/venv
mcp_server/venv/bin/pip install -r mcp_server/requirements.txt
mcp_server/venv/bin/pip install osmium  # For processing OSM data
```

3. **Install curvature library (for data processing):**

```bash
cd ~/Documents/Programming
git clone https://github.com/adamfranco/curvature.git
cd curvature
pip install -e .
```

### Preparing Data

Download and process OpenStreetMap data for your region:

```bash
# Download OSM data (example: Vermont)
curl -L -o /tmp/vermont-latest.osm.pbf \
  https://download.geofabrik.de/north-america/us/vermont-latest.osm.pbf

# Process through curvature pipeline (requires curvature library)
cd ~/Documents/Programming/curvature
python bin/curvature-collect /tmp/vermont-latest.osm.pbf | \
  python bin/curvature-pp add_segments | \
  python bin/curvature-pp add_segment_length_and_radius | \
  python bin/curvature-pp add_segment_curvature | \
  python bin/curvature-pp roll_up_curvature | \
  python bin/curvature-pp roll_up_length > /tmp/vermont-latest.msgpack
```

**Other data sources:**
- **US States**: https://download.geofabrik.de/north-america/us.html
- **Worldwide**: https://download.geofabrik.de/

### Usage with Claude Code

The server is pre-configured in `.claude/mcp.json`. Simply:

1. Open this project in Claude Code
2. The MCP server will be automatically loaded
3. Ask Claude to use the curvature tools!

**Example prompts:**

```
Load the Vermont curvature data from /tmp/vermont-latest.msgpack

Find the top 10 curviest roads in Vermont

Search for roads with curvature over 500 and at least 20km long

Get details about Vermont Route 100
```

### Usage with Claude API

Configure the MCP server in your Claude API code:

```python
import anthropic

client = anthropic.Anthropic()

response = client.beta.messages.create(
    model="claude-opus-4-5",
    max_tokens=2000,
    messages=[{
        "role": "user",
        "content": "Find the curviest roads in Vermont over 15km long"
    }],
    mcp_servers=[{
        "type": "stdio",
        "command": "mcp_server/venv/bin/python",
        "args": ["-m", "mcp_server.server"],
        "env": {"PYTHONPATH": "."}
    }],
    tools=[{
        "type": "mcp_toolset",
        "mcp_server_name": "curvature"
    }],
    betas=["mcp-client-2025-11-20"]
)
```

## 🛠️ Available Tools

### `load_curvature_data`
Load processed curvature data from a msgpack file.

**Parameters:**
- `file_path` (required): Absolute path to .msgpack file
- `data_id` (optional): Identifier for this dataset (default: "default")

### `search_roads`
Search for roads matching specific criteria.

**Parameters:**
- `data_id` (optional): Dataset to search (default: "default")
- `min_curvature` (optional): Minimum curvature score
- `max_curvature` (optional): Maximum curvature score
- `min_length_km` (optional): Minimum road length in km
- `surface` (optional): Filter by surface type (e.g., "paved", "asphalt")
- `name_contains` (optional): Filter by name (case-insensitive)
- `limit` (optional): Max results to return (default: 20)

### `get_road_details`
Get detailed information about a specific road.

**Parameters:**
- `data_id` (optional): Dataset to search
- `road_id` (optional): Road collection ID
- `name` (optional): Road name (alternative to road_id)

### `list_loaded_datasets`
List all currently loaded curvature datasets and their statistics.

## 📊 Example Output

**Loading data:**
```json
{
  "status": "success",
  "data_id": "vermont",
  "collections_loaded": 134850,
  "statistics": {
    "total_collections": 134850,
    "average_curvature": 198.8,
    "max_curvature": 107938.1
  }
}
```

**Searching for curvy roads:**
```json
{
  "status": "success",
  "total_matches": 1021,
  "results": [
    {
      "name": "Vermont Route 100",
      "curvature": 8944.52,
      "length_km": 25.02,
      "length_mi": 15.55,
      "surface": "asphalt",
      "ways_count": 42
    }
  ]
}
```

## 🧪 Testing

Test the tools locally without MCP:

```bash
# Test with data
PYTHONPATH=. mcp_server/venv/bin/python mcp_server/test_tools.py /tmp/vermont-latest.msgpack

# Test without data (basic functionality)
PYTHONPATH=. mcp_server/venv/bin/python mcp_server/test_tools.py
```

## 📁 Project Structure

```
curvature-mcp/
├── .claude/
│   └── mcp.json           # Claude Code configuration
├── mcp_server/
│   ├── __init__.py        # Package init
│   ├── server.py          # Main MCP server (stdio transport)
│   ├── tools.py           # Tool definitions and implementations
│   ├── test_tools.py      # Local testing script
│   ├── requirements.txt   # Python dependencies
│   ├── venv/             # Virtual environment (gitignored)
│   └── README.md         # Detailed MCP server docs
├── README.md             # This file
├── .gitignore            # Git ignore rules
└── LICENSE               # License file
```

## 🔧 Development

### Adding New Tools

1. Create a new tool class in `mcp_server/tools.py`:

```python
class MyNewTool(CurvatureTool):
    def __init__(self):
        super().__init__(
            name="my_tool",
            description="What this tool does",
            input_schema={
                "type": "object",
                "properties": {
                    "param1": {"type": "string", "description": "..."}
                },
                "required": ["param1"]
            }
        )

    def _execute_sync(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        # Your implementation
        return {"status": "success", "result": "..."}
```

2. Add to `ALL_TOOLS` list
3. Test with `test_tools.py`

### Performance Notes

- **Loading data**: Fast (Vermont 317MB loads in seconds)
- **Search**: Very fast (in-memory filtering of 134K+ collections)
- **Memory**: Scales with dataset size (~500MB RAM for Vermont)

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project follows the same license as the [curvature](https://github.com/adamfranco/curvature) project.

## 🙏 Credits

- **[Curvature](https://github.com/adamfranco/curvature)** by Adam Franco - The core road analysis library
- **[OpenStreetMap](https://www.openstreetmap.org/)** - Map data source
- **[Anthropic](https://www.anthropic.com/)** - MCP protocol and Claude

## 🔗 Links

- **Curvature Project**: https://github.com/adamfranco/curvature
- **MCP Documentation**: https://modelcontextprotocol.io/
- **OpenStreetMap Data**: https://download.geofabrik.de/
- **Claude Code**: https://claude.com/claude-code

## 📧 Support

For issues and questions:
- **MCP Server Issues**: [Open an issue](https://github.com/GeorgeSmith-Sweeper/curvature-mcp/issues)
- **Curvature Library**: See the [main curvature repo](https://github.com/adamfranco/curvature)

---

**Made with ❤️ for motorcyclists and driving enthusiasts**

🤖 *Generated with [Claude Code](https://claude.com/claude-code)*
