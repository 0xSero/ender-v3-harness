"""
Main CLI Interface
Interactive command-line interface for the Ender 3 agentic harness.
"""

import os
import sys
import logging
import yaml
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.logging import RichHandler
from rich.table import Table
from rich import print as rprint

from .printer_comm import PrinterCommunication
from .safety import SafetyValidator, PrinterLimits
from .gcode_tools import GCodeTools
from .agent import create_agent, PrinterAgent

# Load environment variables
load_dotenv()

console = Console()


def setup_logging(level: str = "INFO"):
    """Setup logging with Rich handler."""
    logging.basicConfig(
        level=level,
        format="%(message)s",
        handlers=[RichHandler(rich_tracebacks=True, console=console)]
    )


def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file."""
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        console.print(f"[yellow]Config file not found: {config_path}[/yellow]")
        return {}


def display_welcome():
    """Display welcome banner."""
    console.print(Panel.fit(
        "[bold cyan]Ender 3 Agentic Harness[/bold cyan]\n"
        "[dim]AI-Powered 3D Printer Control System[/dim]\n\n"
        "Type your commands in natural language and the AI will control your printer.",
        title="🖨️  Welcome",
        border_style="cyan"
    ))


def display_printer_info(printer: PrinterCommunication):
    """Display printer connection information."""
    table = Table(title="Printer Status")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Port", printer.port)
    table.add_row("Baud Rate", str(printer.baud))
    table.add_row("Connected", "✓ Yes" if printer.is_connected else "✗ No")

    if printer.is_connected:
        # Get current status
        temps = printer.get_temperature()
        if temps:
            table.add_row(
                "Hotend Temp",
                f"{temps.get('hotend_current', 0):.1f}°C / {temps.get('hotend_target', 0):.1f}°C"
            )
            table.add_row(
                "Bed Temp",
                f"{temps.get('bed_current', 0):.1f}°C / {temps.get('bed_target', 0):.1f}°C"
            )

        position = printer.get_position()
        if position:
            pos_str = f"X:{position.get('X', 0):.2f} Y:{position.get('Y', 0):.2f} " \
                     f"Z:{position.get('Z', 0):.2f}"
            table.add_row("Position", pos_str)

    console.print(table)


def display_available_commands():
    """Display available AI capabilities."""
    console.print("\n[bold cyan]Available Commands:[/bold cyan]")
    console.print("  • Natural language commands (e.g., 'home the printer', 'heat the bed to 60°C')")
    console.print("  • [cyan]/status[/cyan] - Show printer status")
    console.print("  • [cyan]/tools[/cyan] - List available tools")
    console.print("  • [cyan]/reset[/cyan] - Reset conversation")
    console.print("  • [cyan]/help[/cyan] - Show this help")
    console.print("  • [cyan]/quit[/cyan] or [cyan]/exit[/cyan] - Exit the program\n")


def display_tools(tools: GCodeTools):
    """Display available tools."""
    table = Table(title="Available G-code Tools")
    table.add_column("Tool Name", style="cyan")
    table.add_column("Description", style="white")

    for tool in tools.get_tool_definitions():
        table.add_row(tool["name"], tool["description"])

    console.print(table)


def interactive_mode(agent: PrinterAgent, printer: PrinterCommunication, tools: GCodeTools):
    """Run interactive command loop."""
    display_welcome()
    display_printer_info(printer)
    display_available_commands()

    console.print("[dim]Tip: Start by asking the AI to home the printer before any movements.[/dim]\n")

    while True:
        try:
            # Get user input
            user_input = Prompt.ask("\n[bold green]You[/bold green]")

            if not user_input.strip():
                continue

            # Handle special commands
            if user_input.lower() in ["/quit", "/exit"]:
                if Confirm.ask("Are you sure you want to exit?"):
                    console.print("[yellow]Shutting down...[/yellow]")
                    break
                continue

            if user_input.lower() == "/help":
                display_available_commands()
                continue

            if user_input.lower() == "/status":
                display_printer_info(printer)
                continue

            if user_input.lower() == "/tools":
                display_tools(tools)
                continue

            if user_input.lower() == "/reset":
                agent.reset_conversation()
                console.print("[yellow]Conversation reset[/yellow]")
                continue

            # Send to AI agent
            console.print("\n[bold cyan]AI Agent[/bold cyan]")
            with console.status("[cyan]Thinking...[/cyan]"):
                response = agent.send_message(user_input)

            # Display response
            console.print(Panel(response, border_style="cyan", title="Response"))

        except KeyboardInterrupt:
            console.print("\n[yellow]Use /quit to exit[/yellow]")
            continue
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {str(e)}")
            logging.exception("Error in interactive mode")


def main():
    """Main entry point."""
    # Load configuration
    config = load_config()

    # Setup logging
    log_level = config.get("logging", {}).get("level", "INFO")
    setup_logging(log_level)

    logger = logging.getLogger(__name__)

    try:
        # Get configuration from environment or config file
        printer_port = os.getenv("PRINTER_PORT") or config.get("printer", {}).get("port", "/dev/ttyUSB0")
        printer_baud = int(os.getenv("PRINTER_BAUD") or config.get("printer", {}).get("baud", 115200))

        # AI provider configuration
        ai_provider = os.getenv("AI_PROVIDER", "anthropic").lower()

        # Get API key
        if ai_provider == "anthropic":
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                console.print("[bold red]Error:[/bold red] ANTHROPIC_API_KEY not set in environment")
                return 1
            model = config.get("ai", {}).get("models", {}).get("anthropic", "claude-sonnet-4-5-20250929")
            base_url = None
        elif ai_provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                console.print("[bold red]Error:[/bold red] OPENAI_API_KEY not set in environment")
                return 1
            model = config.get("ai", {}).get("models", {}).get("openai", "gpt-4-turbo-preview")
            base_url = None
        elif ai_provider == "custom":
            api_key = os.getenv("CUSTOM_API_KEY", "dummy")  # Some local models don't need keys
            base_url = os.getenv("CUSTOM_API_BASE")
            if not base_url:
                console.print("[bold red]Error:[/bold red] CUSTOM_API_BASE not set for custom provider")
                return 1
            model = os.getenv("CUSTOM_MODEL") or config.get("ai", {}).get("models", {}).get("custom", "llama3")
        else:
            console.print(f"[bold red]Error:[/bold red] Unknown AI provider: {ai_provider}")
            return 1

        # Initialize printer connection
        console.print(f"[cyan]Connecting to printer on {printer_port}...[/cyan]")
        printer = PrinterCommunication(printer_port, printer_baud)

        if not printer.connect():
            console.print("[bold red]Failed to connect to printer![/bold red]")
            console.print(f"[yellow]Please check:[/yellow]")
            console.print(f"  • Printer is powered on")
            console.print(f"  • USB cable is connected")
            console.print(f"  • Port {printer_port} is correct")
            console.print(f"  • No other software is using the printer")
            return 1

        # Initialize safety validator
        specs = config.get("printer", {}).get("specs", {})
        limits = PrinterLimits(
            max_x=specs.get("bed_size", {}).get("x", 220),
            max_y=specs.get("bed_size", {}).get("y", 220),
            max_z=specs.get("bed_size", {}).get("z", 250),
            max_temp_hotend=specs.get("max_temps", {}).get("hotend", 240),
            max_temp_bed=specs.get("max_temps", {}).get("bed", 100),
            max_feedrate=specs.get("max_feedrate", 3000)
        )
        safety = SafetyValidator(limits, enabled=config.get("safety", {}).get("enabled", True))

        # Initialize tools
        tools = GCodeTools(printer, safety)

        # Initialize AI agent
        system_prompt = config.get("ai", {}).get("system_prompt", "You are an AI controlling a 3D printer.")
        console.print(f"[cyan]Initializing AI agent ({ai_provider} - {model})...[/cyan]")

        agent = create_agent(
            provider_type=ai_provider,
            api_key=api_key,
            model=model,
            tools=tools,
            system_prompt=system_prompt,
            base_url=base_url
        )

        console.print("[green]✓ System initialized successfully![/green]\n")

        # Run interactive mode
        interactive_mode(agent, printer, tools)

        # Cleanup
        printer.disconnect()
        console.print("[green]Goodbye![/green]")
        return 0

    except Exception as e:
        console.print(f"[bold red]Fatal error:[/bold red] {str(e)}")
        logging.exception("Fatal error")
        return 1


if __name__ == "__main__":
    sys.exit(main())
