"""
Printer Communication Layer
Handles serial communication with the Ender 3 3D printer.
"""

import serial
import time
import logging
from typing import Optional, List
from threading import Lock

logger = logging.getLogger(__name__)


class PrinterCommunication:
    """Manages serial communication with the Ender 3 printer."""

    def __init__(self, port: str, baud: int = 115200, timeout: int = 10):
        """
        Initialize printer communication.

        Args:
            port: Serial port (e.g., /dev/ttyUSB0 or COM3)
            baud: Baud rate (default: 115200 for Ender 3)
            timeout: Read timeout in seconds
        """
        self.port = port
        self.baud = baud
        self.timeout = timeout
        self.serial: Optional[serial.Serial] = None
        self.lock = Lock()
        self.is_connected = False
        self._response_buffer: List[str] = []

    def connect(self) -> bool:
        """
        Establish connection to the printer.

        Returns:
            True if connected successfully, False otherwise
        """
        try:
            logger.info(f"Connecting to printer on {self.port} at {self.baud} baud...")
            self.serial = serial.Serial(
                port=self.port,
                baudrate=self.baud,
                timeout=self.timeout,
                write_timeout=self.timeout
            )

            # Wait for printer to initialize
            time.sleep(2)

            # Clear any startup messages
            self._clear_buffer()

            # Test connection with M115 (get firmware info)
            response = self.send_gcode("M115")

            if response and any("ok" in line.lower() for line in response):
                self.is_connected = True
                logger.info("Successfully connected to printer")
                logger.info(f"Firmware info: {' '.join(response)}")
                return True
            else:
                logger.error("Printer did not respond correctly")
                self.disconnect()
                return False

        except serial.SerialException as e:
            logger.error(f"Failed to connect to printer: {e}")
            return False

    def disconnect(self):
        """Close the serial connection."""
        if self.serial and self.serial.is_open:
            logger.info("Disconnecting from printer...")
            self.serial.close()
            self.is_connected = False
            logger.info("Disconnected")

    def _clear_buffer(self):
        """Clear the serial input buffer."""
        if self.serial and self.serial.is_open:
            self.serial.reset_input_buffer()
            self.serial.reset_output_buffer()

    def send_gcode(self, command: str, wait_for_ok: bool = True) -> List[str]:
        """
        Send a G-code command to the printer.

        Args:
            command: G-code command to send
            wait_for_ok: Wait for 'ok' response from printer

        Returns:
            List of response lines from the printer
        """
        if not self.is_connected or not self.serial:
            logger.error("Cannot send command: Not connected to printer")
            return ["ERROR: Not connected"]

        with self.lock:
            try:
                # Clean the command
                command = command.strip()
                if not command:
                    return []

                logger.debug(f"Sending G-code: {command}")

                # Send command
                self.serial.write(f"{command}\n".encode('utf-8'))
                self.serial.flush()

                # Read response
                responses = []
                start_time = time.time()

                while True:
                    if time.time() - start_time > self.timeout:
                        logger.warning(f"Timeout waiting for response to: {command}")
                        break

                    if self.serial.in_waiting > 0:
                        line = self.serial.readline().decode('utf-8', errors='ignore').strip()
                        if line:
                            logger.debug(f"Printer response: {line}")
                            responses.append(line)

                            # Check for completion
                            if wait_for_ok and "ok" in line.lower():
                                break
                            # Check for errors
                            if "error" in line.lower():
                                logger.error(f"Printer error: {line}")
                                break
                    else:
                        time.sleep(0.01)

                return responses

            except Exception as e:
                logger.error(f"Error sending G-code '{command}': {e}")
                return [f"ERROR: {str(e)}"]

    def send_gcode_batch(self, commands: List[str]) -> List[List[str]]:
        """
        Send multiple G-code commands in sequence.

        Args:
            commands: List of G-code commands

        Returns:
            List of response lists for each command
        """
        responses = []
        for command in commands:
            response = self.send_gcode(command)
            responses.append(response)
            # Small delay between commands
            time.sleep(0.05)
        return responses

    def get_position(self) -> Optional[dict]:
        """
        Get current printer position.

        Returns:
            Dictionary with X, Y, Z, E positions or None if failed
        """
        response = self.send_gcode("M114")

        for line in response:
            if "X:" in line:
                try:
                    # Parse position: "X:0.00 Y:0.00 Z:0.00 E:0.00"
                    parts = line.split()
                    position = {}
                    for part in parts:
                        if ":" in part:
                            axis, value = part.split(":")
                            position[axis] = float(value)
                    return position
                except Exception as e:
                    logger.error(f"Failed to parse position: {e}")
                    return None

        return None

    def get_temperature(self) -> Optional[dict]:
        """
        Get current temperatures.

        Returns:
            Dictionary with hotend and bed temperatures or None if failed
        """
        response = self.send_gcode("M105")

        for line in response:
            if "T:" in line:
                try:
                    # Parse temps: "ok T:25.0 /0.0 B:24.0 /0.0"
                    temps = {}
                    if "T:" in line:
                        temp_str = line.split("T:")[1].split()[0]
                        temps["hotend_current"] = float(temp_str)
                    if "/":
                        target = line.split("T:")[1].split("/")[1].split()[0]
                        temps["hotend_target"] = float(target)
                    if "B:" in line:
                        bed_str = line.split("B:")[1].split()[0]
                        temps["bed_current"] = float(bed_str)
                        target = line.split("B:")[1].split("/")[1].split()[0]
                        temps["bed_target"] = float(target)
                    return temps
                except Exception as e:
                    logger.error(f"Failed to parse temperature: {e}")
                    return None

        return None

    def emergency_stop(self):
        """Send emergency stop command to the printer."""
        logger.warning("EMERGENCY STOP TRIGGERED!")
        if self.serial and self.serial.is_open:
            try:
                self.serial.write(b"M112\n")
                self.serial.flush()
            except Exception as e:
                logger.error(f"Failed to send emergency stop: {e}")

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
