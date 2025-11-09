#!/usr/bin/env python3
"""
Quick test script to verify printer connection.
Run this before using the full harness to ensure your printer is connected correctly.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

from ender_harness.printer_comm import PrinterCommunication

console = Console()


def test_connection():
    """Test printer connection."""
    load_dotenv()

    # Get port from environment or use default
    port = os.getenv("PRINTER_PORT", "/dev/ttyUSB0")
    baud = int(os.getenv("PRINTER_BAUD", "115200"))

    console.print(Panel.fit(
        "[bold cyan]Ender 3 Connection Test[/bold cyan]\n"
        "This will test the connection to your printer.",
        border_style="cyan"
    ))

    console.print(f"\n[cyan]Port:[/cyan] {port}")
    console.print(f"[cyan]Baud rate:[/cyan] {baud}\n")

    # Try to connect
    console.print("[yellow]Attempting to connect...[/yellow]")

    printer = PrinterCommunication(port, baud)

    if not printer.connect():
        console.print("\n[bold red]❌ Connection failed![/bold red]\n")
        console.print("[yellow]Troubleshooting steps:[/yellow]")
        console.print("1. Check that the printer is powered on")
        console.print("2. Verify the USB cable is connected")
        console.print(f"3. Confirm the port {port} is correct:")
        console.print("   Linux: ls /dev/ttyUSB* /dev/ttyACM*")
        console.print("   macOS: ls /dev/cu.usb*")
        console.print("   Windows: Check Device Manager for COM port")
        console.print("4. Check permissions (Linux):")
        console.print("   sudo usermod -a -G dialout $USER")
        console.print("5. Ensure no other software is using the printer")
        return False

    console.print("\n[bold green]✓ Connected successfully![/bold green]\n")

    # Get firmware info
    console.print("[cyan]Testing commands...[/cyan]")

    # Test M115 (firmware info)
    console.print("\n[yellow]Getting firmware info (M115)...[/yellow]")
    response = printer.send_gcode("M115")
    for line in response:
        console.print(f"  {line}")

    # Test M105 (temperature)
    console.print("\n[yellow]Getting temperature (M105)...[/yellow]")
    temps = printer.get_temperature()
    if temps:
        console.print(f"  Hotend: {temps.get('hotend_current', 0):.1f}°C "
                     f"(target: {temps.get('hotend_target', 0):.1f}°C)")
        console.print(f"  Bed: {temps.get('bed_current', 0):.1f}°C "
                     f"(target: {temps.get('bed_target', 0):.1f}°C)")

    # Test M114 (position)
    console.print("\n[yellow]Getting position (M114)...[/yellow]")
    pos = printer.get_position()
    if pos:
        console.print(f"  X: {pos.get('X', 0):.2f}mm")
        console.print(f"  Y: {pos.get('Y', 0):.2f}mm")
        console.print(f"  Z: {pos.get('Z', 0):.2f}mm")
        console.print(f"  E: {pos.get('E', 0):.2f}mm")

    # Disconnect
    printer.disconnect()

    console.print("\n[bold green]✓ All tests passed![/bold green]")
    console.print("\n[cyan]Your printer is ready to use with the agentic harness.[/cyan]")
    console.print("[dim]Run: python -m src.ender_harness.main[/dim]\n")

    return True


if __name__ == "__main__":
    try:
        success = test_connection()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        console.print("\n[yellow]Test cancelled[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
