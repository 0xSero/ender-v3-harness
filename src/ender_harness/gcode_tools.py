"""
G-code Tools for AI Agent
Defines the tool interface that the AI can use to control the printer.
"""

import logging
from typing import Dict, Any, List, Optional
from .printer_comm import PrinterCommunication
from .safety import SafetyValidator

logger = logging.getLogger(__name__)


class GCodeTools:
    """Collection of tools for the AI agent to control the printer."""

    def __init__(self, printer: PrinterCommunication, safety: SafetyValidator):
        """
        Initialize G-code tools.

        Args:
            printer: Printer communication instance
            safety: Safety validator instance
        """
        self.printer = printer
        self.safety = safety

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        """
        Get tool definitions in OpenAI/Anthropic tool format.

        Returns:
            List of tool definitions
        """
        return [
            {
                "name": "home_all",
                "description": "Home all axes (X, Y, Z) to their origin positions. "
                              "This must be done before any movement operations. "
                              "The printer will move all axes to their endstops.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "home_axis",
                "description": "Home a specific axis to its origin position.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "axis": {
                            "type": "string",
                            "enum": ["X", "Y", "Z"],
                            "description": "The axis to home (X, Y, or Z)"
                        }
                    },
                    "required": ["axis"]
                }
            },
            {
                "name": "move_to",
                "description": "Move the print head to specified coordinates. "
                              "Printer must be homed first. Coordinates in mm.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "x": {
                            "type": "number",
                            "description": "X coordinate (0-220mm)",
                            "minimum": 0,
                            "maximum": 220
                        },
                        "y": {
                            "type": "number",
                            "description": "Y coordinate (0-220mm)",
                            "minimum": 0,
                            "maximum": 220
                        },
                        "z": {
                            "type": "number",
                            "description": "Z coordinate (0-250mm)",
                            "minimum": 0,
                            "maximum": 250
                        },
                        "feedrate": {
                            "type": "integer",
                            "description": "Movement speed in mm/min (default: 1500)",
                            "minimum": 0,
                            "maximum": 3000,
                            "default": 1500
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "set_hotend_temp",
                "description": "Set the hotend (nozzle) temperature. Max 240°C for Ender 3.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "temperature": {
                            "type": "integer",
                            "description": "Target temperature in Celsius (0-240)",
                            "minimum": 0,
                            "maximum": 240
                        },
                        "wait": {
                            "type": "boolean",
                            "description": "Wait for temperature to be reached before continuing",
                            "default": False
                        }
                    },
                    "required": ["temperature"]
                }
            },
            {
                "name": "set_bed_temp",
                "description": "Set the heated bed temperature. Max 100°C for Ender 3.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "temperature": {
                            "type": "integer",
                            "description": "Target temperature in Celsius (0-100)",
                            "minimum": 0,
                            "maximum": 100
                        },
                        "wait": {
                            "type": "boolean",
                            "description": "Wait for temperature to be reached before continuing",
                            "default": False
                        }
                    },
                    "required": ["temperature"]
                }
            },
            {
                "name": "get_position",
                "description": "Get the current position of all axes (X, Y, Z, E).",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "get_temperature",
                "description": "Get current and target temperatures for hotend and bed.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "extrude",
                "description": "Extrude or retract filament. Hotend must be at temperature first.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "amount": {
                            "type": "number",
                            "description": "Amount to extrude in mm (negative to retract)",
                            "minimum": -100,
                            "maximum": 100
                        },
                        "feedrate": {
                            "type": "integer",
                            "description": "Extrusion speed in mm/min (default: 300)",
                            "minimum": 0,
                            "maximum": 1000,
                            "default": 300
                        }
                    },
                    "required": ["amount"]
                }
            },
            {
                "name": "auto_bed_level",
                "description": "Perform automatic bed leveling (if equipped with BLTouch or similar).",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "disable_motors",
                "description": "Disable stepper motors, allowing manual movement of axes.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "send_raw_gcode",
                "description": "Send a raw G-code command directly to the printer. "
                              "Use only when no other tool fits the need.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "The G-code command to send (e.g., 'M114', 'G28')"
                        }
                    },
                    "required": ["command"]
                }
            },
            {
                "name": "emergency_stop",
                "description": "EMERGENCY: Immediately stop all printer operations. "
                              "Use only in dangerous situations.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        ]

    # Tool implementations

    def home_all(self) -> Dict[str, Any]:
        """Home all axes."""
        logger.info("Homing all axes...")
        response = self.printer.send_gcode("G28")
        self.safety.set_homed(True)
        return {
            "success": True,
            "message": "All axes homed successfully",
            "printer_response": response
        }

    def home_axis(self, axis: str) -> Dict[str, Any]:
        """Home a specific axis."""
        axis = axis.upper()
        if axis not in ["X", "Y", "Z"]:
            return {"success": False, "error": f"Invalid axis: {axis}"}

        logger.info(f"Homing {axis} axis...")
        response = self.printer.send_gcode(f"G28 {axis}")

        # Mark as homed if all axes have been homed
        return {
            "success": True,
            "message": f"{axis} axis homed successfully",
            "printer_response": response
        }

    def move_to(self, x: Optional[float] = None, y: Optional[float] = None,
                z: Optional[float] = None, feedrate: int = 1500) -> Dict[str, Any]:
        """Move to specified position."""
        # Validate position
        valid, error = self.safety.validate_position(x, y, z)
        if not valid:
            return {"success": False, "error": error}

        # Validate feedrate
        valid, error = self.safety.validate_feedrate(feedrate)
        if not valid:
            return {"success": False, "error": error}

        # Build G-code command
        parts = ["G0"]
        if x is not None:
            parts.append(f"X{x:.2f}")
        if y is not None:
            parts.append(f"Y{y:.2f}")
        if z is not None:
            parts.append(f"Z{z:.2f}")
        parts.append(f"F{feedrate}")

        command = " ".join(parts)
        logger.info(f"Moving to position: {command}")
        response = self.printer.send_gcode(command)

        return {
            "success": True,
            "message": f"Moved to X={x}, Y={y}, Z={z} at {feedrate}mm/min",
            "printer_response": response
        }

    def set_hotend_temp(self, temperature: int, wait: bool = False) -> Dict[str, Any]:
        """Set hotend temperature."""
        # Validate temperature
        valid, error = self.safety.validate_temperature(temperature, "hotend")
        if not valid:
            return {"success": False, "error": error}

        command = f"M{'109' if wait else '104'} S{temperature}"
        logger.info(f"Setting hotend temperature to {temperature}°C (wait={wait})")
        response = self.printer.send_gcode(command)

        return {
            "success": True,
            "message": f"Hotend temperature set to {temperature}°C" +
                      (" (waiting)" if wait else ""),
            "printer_response": response
        }

    def set_bed_temp(self, temperature: int, wait: bool = False) -> Dict[str, Any]:
        """Set bed temperature."""
        # Validate temperature
        valid, error = self.safety.validate_temperature(temperature, "bed")
        if not valid:
            return {"success": False, "error": error}

        command = f"M{'190' if wait else '140'} S{temperature}"
        logger.info(f"Setting bed temperature to {temperature}°C (wait={wait})")
        response = self.printer.send_gcode(command)

        return {
            "success": True,
            "message": f"Bed temperature set to {temperature}°C" +
                      (" (waiting)" if wait else ""),
            "printer_response": response
        }

    def get_position(self) -> Dict[str, Any]:
        """Get current position."""
        position = self.printer.get_position()
        if position:
            return {
                "success": True,
                "position": position
            }
        else:
            return {
                "success": False,
                "error": "Failed to get position"
            }

    def get_temperature(self) -> Dict[str, Any]:
        """Get current temperatures."""
        temps = self.printer.get_temperature()
        if temps:
            return {
                "success": True,
                "temperatures": temps
            }
        else:
            return {
                "success": False,
                "error": "Failed to get temperature"
            }

    def extrude(self, amount: float, feedrate: int = 300) -> Dict[str, Any]:
        """Extrude or retract filament."""
        # Validate extrusion amount
        valid, error = self.safety.validate_extrusion(amount)
        if not valid:
            return {"success": False, "error": error}

        # Check temperature before extruding
        temps = self.printer.get_temperature()
        if temps and temps.get("hotend_current", 0) < 170:
            return {
                "success": False,
                "error": "Hotend temperature too low for extrusion (minimum 170°C)"
            }

        # Set relative positioning for extruder
        self.printer.send_gcode("M83")

        # Extrude
        command = f"G1 E{amount:.2f} F{feedrate}"
        logger.info(f"Extruding {amount}mm at {feedrate}mm/min")
        response = self.printer.send_gcode(command)

        return {
            "success": True,
            "message": f"{'Extruded' if amount > 0 else 'Retracted'} {abs(amount)}mm",
            "printer_response": response
        }

    def auto_bed_level(self) -> Dict[str, Any]:
        """Perform auto bed leveling."""
        logger.info("Starting auto bed leveling...")
        response = self.printer.send_gcode("G29")
        return {
            "success": True,
            "message": "Auto bed leveling completed",
            "printer_response": response
        }

    def disable_motors(self) -> Dict[str, Any]:
        """Disable stepper motors."""
        logger.info("Disabling motors...")
        response = self.printer.send_gcode("M84")
        self.safety.set_homed(False)  # Motors disabled, need to home again
        return {
            "success": True,
            "message": "Motors disabled. You can now move axes manually.",
            "printer_response": response
        }

    def send_raw_gcode(self, command: str) -> Dict[str, Any]:
        """Send raw G-code command."""
        logger.info(f"Sending raw G-code: {command}")
        response = self.printer.send_gcode(command)
        return {
            "success": True,
            "message": f"Sent command: {command}",
            "printer_response": response
        }

    def emergency_stop(self) -> Dict[str, Any]:
        """Emergency stop."""
        logger.warning("EMERGENCY STOP ACTIVATED")
        self.printer.emergency_stop()
        return {
            "success": True,
            "message": "EMERGENCY STOP - All operations halted!"
        }

    def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool by name with given parameters.

        Args:
            tool_name: Name of the tool to execute
            parameters: Parameters for the tool

        Returns:
            Result dictionary
        """
        # Map tool names to methods
        tool_map = {
            "home_all": self.home_all,
            "home_axis": self.home_axis,
            "move_to": self.move_to,
            "set_hotend_temp": self.set_hotend_temp,
            "set_bed_temp": self.set_bed_temp,
            "get_position": self.get_position,
            "get_temperature": self.get_temperature,
            "extrude": self.extrude,
            "auto_bed_level": self.auto_bed_level,
            "disable_motors": self.disable_motors,
            "send_raw_gcode": self.send_raw_gcode,
            "emergency_stop": self.emergency_stop
        }

        if tool_name not in tool_map:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}"
            }

        try:
            method = tool_map[tool_name]
            result = method(**parameters)
            return result
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return {
                "success": False,
                "error": f"Tool execution failed: {str(e)}"
            }
