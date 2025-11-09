# Ender 3 Agentic Harness

🤖 **AI-Powered 3D Printer Control System**

An extensible, intelligent harness for controlling your Creality Ender 3 3D printer using natural language commands. Built with safety-first design and support for multiple AI providers.

## Features

- 🎯 **Natural Language Control** - Command your printer using plain English
- 🔒 **Safety First** - Built-in validation and bounds checking
- 🔌 **Provider Agnostic** - Works with Anthropic Claude, OpenAI, or local models
- 🛠️ **Extensible** - Easy to add new tools and capabilities
- 📊 **Real-time Feedback** - Live status updates from the printer
- 🎨 **Beautiful CLI** - Rich terminal interface with colors and formatting

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    User Interface                    │
│           (Natural Language Commands)                │
└─────────────────┬───────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────┐
│                  AI Agent Layer                      │
│   (Anthropic Claude / OpenAI / Local Models)        │
└─────────────────┬───────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────┐
│                G-code Tool System                    │
│  (Structured tools: move, heat, extrude, etc.)     │
└─────────────────┬───────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────┐
│               Safety Validator                       │
│     (Bounds checking, thermal protection)           │
└─────────────────┬───────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────┐
│           Printer Communication Layer                │
│        (Serial/USB - 115200 baud)                   │
└─────────────────┬───────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────┐
│              Creality Ender 3                        │
│            (Marlin Firmware)                         │
└─────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Creality Ender 3 3D printer
- USB cable to connect printer to computer
- API key for your chosen AI provider (Anthropic, OpenAI, or local model setup)

### Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd ender-v3-harness
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Find your printer port:**

   On Linux:
   ```bash
   ls /dev/ttyUSB* /dev/ttyACM*
   # Usually /dev/ttyUSB0
   ```

   On macOS:
   ```bash
   ls /dev/cu.usb*
   # Usually /dev/cu.usbserial-*
   ```

   On Windows:
   ```bash
   # Check Device Manager for COM port
   # Usually COM3, COM4, etc.
   ```

5. **Update .env file:**
   ```env
   # Choose your AI provider
   AI_PROVIDER=anthropic  # or openai, or custom

   # Add your API key
   ANTHROPIC_API_KEY=sk-ant-...
   # OR
   OPENAI_API_KEY=sk-...
   # OR for local models (Ollama, LM Studio, etc.)
   CUSTOM_API_BASE=http://localhost:11434/v1
   CUSTOM_MODEL=llama3

   # Set your printer port
   PRINTER_PORT=/dev/ttyUSB0  # or COM3 on Windows
   ```

### Running

```bash
python -m src.ender_harness.main
```

Or:

```bash
cd src
python -m ender_harness.main
```

## Usage Examples

Once running, you can use natural language commands:

### Basic Operations

```
You: Home the printer
AI: I'll home all axes for you...

You: What's the current temperature?
AI: Let me check... The hotend is at 25°C and the bed is at 24°C

You: Heat the bed to 60 degrees
AI: Setting bed temperature to 60°C...

You: Move the print head to the center
AI: I'll move to the center of the bed (X=110, Y=110)...
```

### Advanced Commands

```
You: Prepare the printer for PLA printing
AI: I'll heat the bed to 60°C and the hotend to 200°C, then home the printer...

You: Do a test extrusion of 10mm
AI: First, I need to ensure the hotend is at temperature...

You: Show me the current position
AI: Current position is X:110.00 Y:110.00 Z:10.00 E:0.00
```

### Special Commands

- `/status` - Show printer status
- `/tools` - List available tools
- `/reset` - Reset conversation history
- `/help` - Show help
- `/quit` - Exit program

## Configuration

### config.yaml

The main configuration file controls printer specifications and behavior:

```yaml
printer:
  port: "/dev/ttyUSB0"  # Overridden by env var
  baud: 115200

  specs:
    bed_size:
      x: 220
      y: 220
      z: 250
    max_temps:
      hotend: 240
      bed: 100
    max_feedrate: 3000

safety:
  enabled: true
  confirm_heating: true
  auto_home: true

ai:
  models:
    anthropic: "claude-sonnet-4-5-20250929"
    openai: "gpt-4-turbo-preview"
    custom: "llama3"
```

## Available Tools

The AI agent has access to these tools:

| Tool | Description |
|------|-------------|
| `home_all` | Home all axes to origin |
| `home_axis` | Home a specific axis (X, Y, or Z) |
| `move_to` | Move to coordinates (X, Y, Z) |
| `set_hotend_temp` | Set hotend temperature (0-240°C) |
| `set_bed_temp` | Set bed temperature (0-100°C) |
| `get_position` | Get current position |
| `get_temperature` | Get current temperatures |
| `extrude` | Extrude or retract filament |
| `auto_bed_level` | Run auto bed leveling |
| `disable_motors` | Disable stepper motors |
| `send_raw_gcode` | Send raw G-code command |
| `emergency_stop` | Emergency stop (M112) |

## AI Provider Setup

### Anthropic Claude (Recommended)

1. Get API key from https://console.anthropic.com/
2. Set in `.env`:
   ```env
   AI_PROVIDER=anthropic
   ANTHROPIC_API_KEY=sk-ant-...
   ```

### OpenAI

1. Get API key from https://platform.openai.com/
2. Set in `.env`:
   ```env
   AI_PROVIDER=openai
   OPENAI_API_KEY=sk-...
   ```

### Local Models (Ollama, LM Studio, etc.)

For maximum privacy and no API costs:

1. **Install Ollama:**
   ```bash
   # macOS/Linux
   curl -fsSL https://ollama.com/install.sh | sh

   # Pull a model
   ollama pull llama3
   ```

2. **Configure .env:**
   ```env
   AI_PROVIDER=custom
   CUSTOM_API_BASE=http://localhost:11434/v1
   CUSTOM_MODEL=llama3
   ```

## Safety Features

The harness includes multiple safety layers:

- ✅ **Bounds Checking** - Validates all coordinates before movement
- ✅ **Temperature Limits** - Enforces safe temperature ranges
- ✅ **Homing Requirement** - Requires homing before movements
- ✅ **Feedrate Limits** - Prevents excessive speeds
- ✅ **Extrusion Limits** - Prevents massive extrusions
- ✅ **Emergency Stop** - M112 command available
- ✅ **Real-time Monitoring** - Checks printer responses

## Troubleshooting

### Can't Connect to Printer

```bash
# Check if port is correct
ls /dev/ttyUSB* /dev/ttyACM*

# Check permissions (Linux)
sudo usermod -a -G dialout $USER
# Log out and back in

# Check if another program is using the port
lsof /dev/ttyUSB0
```

### AI Not Responding

- Check API key is correct
- Verify internet connection (for cloud providers)
- Check API rate limits
- For local models, ensure Ollama/LM Studio is running

### Printer Commands Failing

- Ensure printer is homed first
- Check printer is not in error state
- Verify G-code compatibility with your firmware
- Check safety limits in config.yaml

## Development

### Project Structure

```
ender-v3-harness/
├── src/
│   └── ender_harness/
│       ├── __init__.py
│       ├── __main__.py
│       ├── main.py           # CLI interface
│       ├── agent.py          # AI agent framework
│       ├── printer_comm.py   # Serial communication
│       ├── gcode_tools.py    # Tool definitions
│       └── safety.py         # Safety validator
├── config.yaml               # Configuration
├── .env                      # Environment variables
├── requirements.txt          # Dependencies
└── README.md                # Documentation
```

### Adding New Tools

1. Add tool definition in `gcode_tools.py`:
   ```python
   {
       "name": "my_new_tool",
       "description": "What this tool does",
       "input_schema": {
           "type": "object",
           "properties": {
               "param": {"type": "string", "description": "Parameter"}
           }
       }
   }
   ```

2. Implement the tool method:
   ```python
   def my_new_tool(self, param: str) -> Dict[str, Any]:
       # Validate with safety layer
       # Send G-code
       # Return result
   ```

3. Add to tool map in `execute_tool()`

## Technical Details

### G-code Reference

Common G-code commands used:

- `G28` - Home axes
- `G0/G1` - Linear move
- `G29` - Auto bed leveling
- `M104` - Set hotend temp
- `M109` - Set hotend temp and wait
- `M140` - Set bed temp
- `M190` - Set bed temp and wait
- `M105` - Get temperature
- `M114` - Get position
- `M84` - Disable motors
- `M112` - Emergency stop

### Serial Communication

- **Baud Rate:** 115200 (Ender 3 default)
- **Protocol:** Text-based G-code over serial
- **Responses:** Lines ending with "ok" or "error"
- **Timeout:** 10 seconds default

### AI Tool Format

Uses Anthropic/OpenAI tool calling format:
```json
{
  "name": "tool_name",
  "description": "What the tool does",
  "input_schema": {
    "type": "object",
    "properties": {...},
    "required": [...]
  }
}
```

## Contributing

Contributions welcome! Areas for improvement:

- [ ] Add support for more printer models
- [ ] Implement G-code file printing
- [ ] Add webcam integration
- [ ] Create web interface
- [ ] Add print progress monitoring
- [ ] Implement filament runout detection
- [ ] Add temperature graphs
- [ ] Support for multi-material printing

## License

MIT License - See LICENSE file for details

## Disclaimer

⚠️ **Safety Warning:**

3D printers involve heating elements and moving parts. Always:
- Monitor your printer during operation
- Never leave printer unattended
- Keep flammable materials away
- Ensure proper ventilation
- Have a fire extinguisher nearby
- Understand the risks before use

The authors are not responsible for any damage, injury, or loss resulting from the use of this software.

## Support

- 📖 [Documentation](./docs/)
- 🐛 [Report Issues](./issues)
- 💬 [Discussions](./discussions)

## Acknowledgments

- Creality for the Ender 3 printer
- Marlin firmware team
- Anthropic for Claude API
- OpenAI for their API format
- The 3D printing community

---

**Happy Printing! 🖨️✨**
