# Quick Start Guide

Get your Ender 3 under AI control in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set:

### For Anthropic Claude (Recommended):
```env
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
PRINTER_PORT=/dev/ttyUSB0  # or COM3 on Windows
```

### For OpenAI:
```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
PRINTER_PORT=/dev/ttyUSB0
```

### For Local Models (Free!):
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull a model
ollama pull llama3
```

Then in `.env`:
```env
AI_PROVIDER=custom
CUSTOM_API_BASE=http://localhost:11434/v1
CUSTOM_MODEL=llama3
PRINTER_PORT=/dev/ttyUSB0
```

## Step 3: Find Your Printer Port

### Linux:
```bash
ls /dev/ttyUSB* /dev/ttyACM*
# Usually /dev/ttyUSB0

# Fix permissions if needed:
sudo usermod -a -G dialout $USER
# Then log out and back in
```

### macOS:
```bash
ls /dev/cu.usb*
# Usually /dev/cu.usbserial-*
```

### Windows:
- Open Device Manager
- Look under "Ports (COM & LPT)"
- Note the COM port number (e.g., COM3)
- Use `PRINTER_PORT=COM3` in .env

## Step 4: Test Connection

```bash
python test_connection.py
```

You should see:
```
✓ Connected successfully!
✓ All tests passed!
```

## Step 5: Run the Harness

```bash
python -m src.ender_harness.main
```

## Step 6: Your First Commands

Once running, try these commands:

```
You: Home the printer
You: What's the current temperature?
You: Move the print head to the center
You: Heat the bed to 60 degrees
```

## Troubleshooting

### "Permission denied" on Linux
```bash
sudo usermod -a -G dialout $USER
# Log out and back in
```

### "Port not found"
```bash
# Check available ports
ls /dev/ttyUSB* /dev/ttyACM*  # Linux/Mac
# Check Device Manager on Windows
```

### "Connection failed"
1. Check printer is powered on
2. Check USB cable is connected
3. Close any other software using the printer (Cura, Pronterface, etc.)
4. Try a different USB cable
5. Try a different USB port on your computer

### "API key invalid"
- Double-check your API key in `.env`
- Make sure there are no extra spaces
- Verify the key is for the correct provider

## Next Steps

- Read [EXAMPLES.md](EXAMPLES.md) for more command ideas
- Check [README.md](README.md) for full documentation
- Explore the configuration in `config.yaml`

## Safety Reminder

⚠️ Always:
- Monitor your printer during operation
- Keep flammable materials away
- Have a fire extinguisher nearby
- Never leave the printer unattended

---

**Happy Printing! 🖨️**
