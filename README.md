# Stepper Driver (FOC)

Repository for a stepper driver project targeting Field-Oriented Control (FOC).

## Status

- Early hardware development.
- This repository currently contains component datasheets under `doc/`.

## Repository contents

- `archives/`: Schematic snapshots.
  - `SCH_双极步进电机 (Bipolar Motors)_2026-01-15-Archive.pdf` — 5-page schematic snapshot (jsPDF export).
- `doc/ICs/`: Datasheets used during component selection / schematic design.
  - `lm2103.pdf`
  - `stm32f303c8.pdf`
  - `XR30N06D.pdf`
- `doc/design_guide/`: Reference materials for design decisions.
- `doc/passive_part/`: Passive component datasheets.

## Schematic

- **EDA Tool**: JLC-PCB EDA (web-based).
- **Current Design**: Bipolar stepper motor driver targeting FOC.
- **Latest Snapshot**: `archives/SCH_双极步进电机 (Bipolar Motors)_2026-01-15-Archive.pdf`
  - 5-page schematic overview (jsPDF export).
  - Shows current component topology and connections.

Key components visible in design:
- **MCU**: STM32F303C8 (ARM Cortex-M4).
- **PWM Switches**: XR30N06D (likely for H-bridge).
- **Gate Driver**: LM2103 (likely for driving gate signals).

## Getting started

At the moment the schematic is in development within JLC-PCB EDA. No standalone source files (KiCad, Eagle, etc.), PCB layout, or BOM export are committed yet.

To view/edit the schematic:
- Open the design in JLC-PCB EDA using the project URL or export.
- Refer to `archives/` for PDF snapshots of the current design state.

If/when those items are added, this README should be updated with:

- Toolchain details for firmware (MCU family, IDE/build system, programmer/debugger).
- Bring-up steps (power checks, gate-driver checks, current sense verification).

## Notes

- If you add new PDFs, prefer placing them under an appropriate `doc/` subfolder (e.g. `doc/ICs/`, `doc/connectors/`, `doc/sensors/`).

## License

No license file is present in the repository yet.
