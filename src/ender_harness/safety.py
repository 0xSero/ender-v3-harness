"""
Safety Validation Layer
Validates G-code commands and parameters before execution.
"""

import logging
from typing import Dict, Any, Tuple, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class PrinterLimits:
    """Physical limits of the printer."""
    max_x: float = 220.0
    max_y: float = 220.0
    max_z: float = 250.0
    max_temp_hotend: int = 240
    max_temp_bed: int = 100
    max_feedrate: int = 3000
    min_temp_hotend: int = 0
    min_temp_bed: int = 0


class SafetyValidator:
    """Validates commands and parameters for safe printer operation."""

    def __init__(self, limits: PrinterLimits, enabled: bool = True):
        """
        Initialize safety validator.

        Args:
            limits: Physical limits of the printer
            enabled: Whether safety checks are enabled
        """
        self.limits = limits
        self.enabled = enabled
        self.homed = False  # Track if printer has been homed

    def validate_position(self, x: Optional[float] = None,
                         y: Optional[float] = None,
                         z: Optional[float] = None) -> Tuple[bool, str]:
        """
        Validate position coordinates.

        Args:
            x, y, z: Position coordinates (optional)

        Returns:
            (is_valid, error_message)
        """
        if not self.enabled:
            return True, ""

        if not self.homed:
            return False, "Printer must be homed before movement (use home_all tool)"

        if x is not None:
            if x < 0 or x > self.limits.max_x:
                return False, f"X position {x} is out of bounds (0-{self.limits.max_x}mm)"

        if y is not None:
            if y < 0 or y > self.limits.max_y:
                return False, f"Y position {y} is out of bounds (0-{self.limits.max_y}mm)"

        if z is not None:
            if z < 0 or z > self.limits.max_z:
                return False, f"Z position {z} is out of bounds (0-{self.limits.max_z}mm)"

        return True, ""

    def validate_temperature(self, temp: int, target: str = "hotend") -> Tuple[bool, str]:
        """
        Validate temperature setting.

        Args:
            temp: Temperature in Celsius
            target: Either "hotend" or "bed"

        Returns:
            (is_valid, error_message)
        """
        if not self.enabled:
            return True, ""

        if target == "hotend":
            if temp < self.limits.min_temp_hotend or temp > self.limits.max_temp_hotend:
                return False, f"Hotend temperature {temp}°C is out of safe range " \
                              f"({self.limits.min_temp_hotend}-{self.limits.max_temp_hotend}°C)"
        elif target == "bed":
            if temp < self.limits.min_temp_bed or temp > self.limits.max_temp_bed:
                return False, f"Bed temperature {temp}°C is out of safe range " \
                              f"({self.limits.min_temp_bed}-{self.limits.max_temp_bed}°C)"
        else:
            return False, f"Unknown temperature target: {target}"

        return True, ""

    def validate_feedrate(self, feedrate: int) -> Tuple[bool, str]:
        """
        Validate feedrate/speed.

        Args:
            feedrate: Feedrate in mm/min

        Returns:
            (is_valid, error_message)
        """
        if not self.enabled:
            return True, ""

        if feedrate < 0 or feedrate > self.limits.max_feedrate:
            return False, f"Feedrate {feedrate} mm/min is out of safe range " \
                          f"(0-{self.limits.max_feedrate} mm/min)"

        return True, ""

    def validate_extrusion(self, amount: float) -> Tuple[bool, str]:
        """
        Validate extrusion amount.

        Args:
            amount: Extrusion amount in mm

        Returns:
            (is_valid, error_message)
        """
        if not self.enabled:
            return True, ""

        # Arbitrary safety limit to prevent massive extrusions
        max_extrusion = 100.0
        if abs(amount) > max_extrusion:
            return False, f"Extrusion amount {amount}mm exceeds safety limit " \
                          f"(±{max_extrusion}mm)"

        return True, ""

    def set_homed(self, homed: bool = True):
        """Mark printer as homed or not homed."""
        self.homed = homed
        logger.info(f"Printer homed status: {homed}")

    def check_thermal_runaway(self, current_temp: float, target_temp: float,
                             temp_type: str = "hotend") -> Tuple[bool, str]:
        """
        Check for potential thermal runaway conditions.

        Args:
            current_temp: Current temperature
            target_temp: Target temperature
            temp_type: "hotend" or "bed"

        Returns:
            (is_safe, warning_message)
        """
        if not self.enabled:
            return True, ""

        # If heating and temperature is way off, warn
        if target_temp > 0 and abs(current_temp - target_temp) > 50:
            return True, f"Warning: {temp_type} temperature {current_temp}°C " \
                         f"is far from target {target_temp}°C. Monitor for thermal issues."

        return True, ""
