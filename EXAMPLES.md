# Usage Examples

## Basic Examples

### 1. First Time Setup

```
You: Home the printer
AI: I'll home all axes to establish the origin point...
    [Executing: home_all]
    ✓ All axes homed successfully

You: What's the current temperature?
AI: Let me check the printer temperatures...
    [Executing: get_temperature]
    Current temperatures:
    - Hotend: 25°C / 0°C (current/target)
    - Bed: 24°C / 0°C (current/target)
```

### 2. Preparing for PLA Print

```
You: Prepare the printer for PLA printing
AI: I'll prepare the printer for PLA printing. This involves:
    1. Homing the printer
    2. Heating the bed to 60°C
    3. Heating the hotend to 200°C

    Let me start...

    [Executing: home_all]
    ✓ All axes homed

    [Executing: set_bed_temp with temperature=60]
    ✓ Bed heating to 60°C

    [Executing: set_hotend_temp with temperature=200]
    ✓ Hotend heating to 200°C

    The printer is now warming up. It will take a few minutes to reach temperature.
```

### 3. Basic Movement

```
You: Move the print head to the center of the bed
AI: I'll move the print head to the center position.
    The Ender 3 bed is 220x220mm, so center is at X=110, Y=110.

    [Executing: move_to with x=110, y=110]
    ✓ Moved to X=110mm, Y=110mm

You: Now move it up 50mm
AI: I'll raise the Z axis by 50mm.
    [Executing: get_position]
    Current Z: 0mm

    [Executing: move_to with z=50]
    ✓ Moved to Z=50mm
```

## Advanced Examples

### 4. Bed Leveling Routine

```
You: Help me level the bed manually
AI: I'll guide you through manual bed leveling. I'll move the nozzle to each corner
    so you can adjust the leveling wheels.

    First, let me home the printer and move to the first corner...

    [Executing: home_all]
    [Executing: move_to with x=30, y=30, z=0]

    The nozzle is now at the front-left corner. Adjust the bed leveling wheel until
    a piece of paper has slight resistance when sliding between the nozzle and bed.

    Let me know when you're ready for the next corner.

You: Ready
AI: Moving to front-right corner...
    [Executing: move_to with x=190, y=30, z=0]

    Adjust the leveling wheel at this corner...
```

### 5. Temperature Management

```
You: Heat the hotend to 210 and wait until it's ready
AI: I'll heat the hotend to 210°C and wait for it to reach temperature.

    [Executing: set_hotend_temp with temperature=210, wait=true]
    Heating... this may take 2-3 minutes.

    ✓ Hotend has reached 210°C and is ready!

You: Cool everything down
AI: I'll turn off all heaters.

    [Executing: set_hotend_temp with temperature=0]
    [Executing: set_bed_temp with temperature=0]

    ✓ All heaters disabled. The printer will cool down naturally.
```

### 6. Filament Loading/Unloading

```
You: I need to load new filament
AI: I'll help you load filament. First, I need to heat the hotend to allow
    filament to flow.

    [Executing: set_hotend_temp with temperature=200, wait=true]
    Heating hotend to 200°C...

    ✓ Hotend ready at 200°C

    Now I'll retract any existing filament first...
    [Executing: extrude with amount=-10]

    Please insert your new filament into the extruder and push it down until
    you feel resistance. Let me know when ready.

You: Filament inserted
AI: Great! I'll now extrude 50mm to load the filament through the hotend.

    [Executing: extrude with amount=50, feedrate=300]

    You should see filament coming out of the nozzle. If not, let me know
    and I can extrude more.
```

### 7. Pre-Print Checklist

```
You: Run a pre-print checklist
AI: I'll run through a comprehensive pre-print checklist for you.

    ✓ Checking printer connection...
    [Executing: get_position]
    ✓ Printer responding

    ✓ Homing all axes...
    [Executing: home_all]
    ✓ Homing complete

    ✓ Checking current position...
    [Executing: get_position]
    Position: X=0, Y=0, Z=0 ✓

    ✓ Testing movement...
    [Executing: move_to with x=110, y=110, z=10]
    ✓ Movement OK

    ✓ Checking temperatures...
    [Executing: get_temperature]
    Hotend: 25°C, Bed: 24°C ✓

    Pre-print checklist complete! Printer is ready.

    Would you like me to start heating for a specific material?
```

## Safety Examples

### 8. Handling Errors

```
You: Move to X 300
AI: I cannot do that. The X coordinate of 300mm exceeds the safe bounds
    of the Ender 3, which has a maximum X position of 220mm.

    Would you like me to move to the maximum X position instead (220mm)?

You: Yes
AI: [Executing: move_to with x=220]
    ✓ Moved to X=220mm (maximum safe position)
```

### 9. Emergency Stop

```
You: STOP EVERYTHING
AI: Executing emergency stop!
    [Executing: emergency_stop]

    ⚠️ EMERGENCY STOP ACTIVATED

    All printer operations have been halted. Please:
    1. Check the printer for any issues
    2. Turn off heaters if needed
    3. Reset the printer if necessary
```

## Utility Examples

### 10. Status Checks

```
You: Give me a full status report
AI: Let me gather all printer status information...

    [Executing: get_position]
    [Executing: get_temperature]

    === ENDER 3 STATUS REPORT ===

    Position:
      X: 110.00 mm
      Y: 110.00 mm
      Z: 10.00 mm
      E: 0.00 mm

    Temperatures:
      Hotend: 205°C / 210°C (current/target)
      Bed: 58°C / 60°C (current/target)

    Status: Heating in progress
```

### 11. Custom G-code

```
You: Send G-code M503 to show firmware settings
AI: I'll send the M503 command to display firmware configuration.

    [Executing: send_raw_gcode with command="M503"]

    Printer response:
    [Full firmware configuration output...]
```

### 12. Auto Bed Leveling (if equipped)

```
You: Run auto bed leveling
AI: I'll run the automatic bed leveling sequence. This will probe multiple
    points on the bed to create a mesh.

    First, let me home the printer...
    [Executing: home_all]
    ✓ Homing complete

    Now starting auto bed leveling...
    [Executing: auto_bed_level]

    Probing bed... this will take about 2 minutes.

    ✓ Auto bed leveling complete! The bed mesh has been stored.
```

## Power User Examples

### 13. Complex Multi-Step Operations

```
You: Prepare for an overnight print - heat to PLA temps, do auto leveling,
     then move to the start position at 0.3mm Z

AI: I'll execute this multi-step preparation sequence:

    Step 1: Homing
    [Executing: home_all]
    ✓ Homed

    Step 2: Heating bed to 60°C
    [Executing: set_bed_temp with temperature=60]
    ✓ Bed heating

    Step 3: Heating hotend to 200°C
    [Executing: set_hotend_temp with temperature=200]
    ✓ Hotend heating

    Step 4: Waiting for temperatures...
    (This may take a few minutes)

    Step 5: Running auto bed leveling
    [Executing: auto_bed_level]
    ✓ Bed leveling complete

    Step 6: Moving to start position
    [Executing: move_to with x=0, y=0, z=0.3]
    ✓ At start position

    All preparation steps complete! Your printer is ready for printing.
```

### 14. Troubleshooting

```
You: The printer isn't moving when I tell it to
AI: Let me help troubleshoot this issue. First, let me check if the motors
    are enabled...

    [Executing: send_raw_gcode with command="M114"]

    I see the issue - the motors might be disabled. Let me home the printer
    which will re-enable them:

    [Executing: home_all]
    ✓ Motors are now enabled

    Let's test movement:
    [Executing: move_to with x=10, y=10]
    ✓ Movement working now!

    The issue was that motors were disabled. This can happen after using
    the disable_motors command or after a period of inactivity.
```

## Tips and Tricks

### Understanding the AI

The AI agent:
- ✅ Understands context from previous messages
- ✅ Can execute multiple tools in sequence
- ✅ Validates all parameters for safety
- ✅ Provides helpful explanations
- ✅ Refuses unsafe operations

### Best Practices

1. **Always home first** after powering on
2. **Check temperatures** before extruding
3. **Use natural language** - the AI understands intent
4. **Ask for explanations** - the AI can teach you about G-code
5. **Monitor operations** - never leave the printer unattended

### Cool Commands to Try

```
"Show me what tools you have available"
"Explain what G28 does"
"What's the difference between M104 and M109?"
"Take the printer through a full warmup sequence"
"Help me change filament from PLA to PETG"
"What should I do before starting a print?"
```
