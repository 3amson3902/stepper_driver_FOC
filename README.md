# Stepper Driver (FOC)

Repository for a bipolar stepper-motor driver with Field-Oriented Control (FOC).

## Status

| Milestone  | Progress                         |
| ---------- | -------------------------------- |
| Schematic  | **~50 %** — half finished |
| PCB Layout | Not started                      |
| Firmware   | Not started                      |

> Last updated: 2026-01-16

## Repository contents

- `archives/` — Schematic snapshots (PDF exports from JLC-PCB EDA).
  - `SCH_双极步进电机 (Bipolar Motors)_2026-01-15-Archive.pdf`
  - `SCH_双极步进电机 (Bipolar Motors)_2026-01-16-Archive.pdf` ← **latest**
- `doc/ICs/` — IC datasheets (gate driver, MCU, MOSFETs).
  - `lm2103.pdf`, `stm32f303c8.pdf`, `XR30N06D.pdf`
- `doc/design_guide/` — Reference materials for design decisions.
- `doc/passive_part/` — Passive component datasheets.
- `notes/` — Miscellaneous design notes (e.g., input power protection).
- `tools/` — Helper utilities (e.g., LM2103 gate-driver calculator).

## Schematic

- **EDA Tool**: JLC-PCB EDA (web-based).
- **Target**: Bipolar stepper motor driver with FOC.
- **Latest Snapshot**: `archives/SCH_双极步进电机 (Bipolar Motors)_2026-01-16-Archive.pdf`

### Block Diagram

```mermaid
flowchart TB
    subgraph Input["Input Power (9.5V – 26.5V)"]
        VIN[DC Input]
        LM5069[LM5069<br/>Hot-Swap + UVLO/OVLO]
        LM5050[LM5050<br/>ORing / Reverse Protection]
        VIN --> LM5069 --> LM5050
    end

    subgraph Power["Power Rails"]
        XL1509[XL1509-12E1<br/>12V @ 2A]
        AP632[AP63205WU<br/>5V @ 2A]
        ME6211[ME6211C33<br/>3.3V LDO]
        LM5050 --> XL1509
        LM5050 --> AP632
        AP632 --> ME6211
    end

    subgraph Drive["Motor Drive (Dual H-Bridge)"]
        direction LR
        subgraph PhaseA["Phase A"]
            DRV_A1[XJNG2103] --> FET_A1[XR30N06D ×2]
            DRV_A2[XJNG2103] --> FET_A2[XR30N06D ×2]
        end
        subgraph PhaseB["Phase B"]
            DRV_B1[XJNG2103] --> FET_B1[XR30N06D ×2]
            DRV_B2[XJNG2103] --> FET_B2[XR30N06D ×2]
        end
        FET_A1 & FET_A2 --> OUT_A[AOUT1 / AOUT2]
        FET_B1 & FET_B2 --> OUT_B[BOUT1 / BOUT2]
    end

    subgraph Sense["Current Sensing"]
        SHUNT_A[100 mΩ Shunt A]
        SHUNT_B[100 mΩ Shunt B]
        INA_A[INA240A1<br/>20× Gain]
        INA_B[INA240A1<br/>20× Gain]
        SHUNT_A --> INA_A
        SHUNT_B --> INA_B
    end

    subgraph MCU["STM32F303C8T6 (Cortex-M4 @ 72 MHz)"]
        PWM[Advanced Timer<br/>Center-Aligned PWM]
        ADC[12-bit ADC<br/>Current Feedback]
        FOC[FOC Algorithm<br/>Clark / Park / PI]
        COMM[USB / RS485 / UART]
    end

    Motor[Bipolar Stepper<br/>2-Phase]

    %% Power flow
    XL1509 -->|VGVDD 12V| Drive
    ME6211 -->|3.3V| MCU
    AP632 -->|5V| Sense
    AP632 -->|5V| COMM

    %% Signal flow (FOC loop)
    PWM -->|PWM_AH/AL| PhaseA
    PWM -->|PWM_BH/BL| PhaseB
    OUT_A --> Motor
    OUT_B --> Motor
    Motor -.->|I_A| SHUNT_A
    Motor -.->|I_B| SHUNT_B
    INA_A -->|I_SENSE_A| ADC
    INA_B -->|I_SENSE_B| ADC
    ADC --> FOC
    FOC --> PWM
```

### FOC Control Loop

```mermaid
flowchart LR
    subgraph Feedback["Current Feedback"]
        IA[I_A measured]
        IB[I_B measured]
    end

    subgraph Transform["Coordinate Transform"]
        Clarke[Clarke<br/>αβ] 
        Park[Park<br/>dq]
    end

    subgraph Control["PI Controllers"]
        PI_d[PI d-axis]
        PI_q[PI q-axis]
    end

    subgraph Inverse["Inverse Transform"]
        IPark[Inverse Park]
        SVPWM[SVPWM /<br/>Duty Calc]
    end

    REF[I_ref] --> PI_d & PI_q
    IA & IB --> Clarke --> Park --> PI_d & PI_q
    PI_d & PI_q --> IPark --> SVPWM --> PWM_OUT[PWM to H-Bridge]
    
    Encoder[θ electrical] -.-> Park & IPark
```

### Major Components

| Category | Part | Qty | Description |
|----------|------|-----|-------------|
| **MCU** | STM32F303C8T6 | 1 | ARM Cortex-M4 @ 72 MHz, FPU, 64 KB Flash |
| **Gate Driver** | XJNG2103 | 4 | LM2103-compatible half-bridge driver |
| **Power MOSFET** | XR30N06D | 8 | 60 V / 30 A N-ch, 17 nC Qg |
| **Current Sense Amp** | INA240A1PWR | 2 | Bidirectional, 20 V/V gain |
| **Shunt Resistor** | — | 2 | 100 mΩ low-side inline |
| **12 V Buck** | XL1509-12E1 | 1 | 2 A, gate-driver supply |
| **5 V Buck** | AP63205WU-7 | 1 | 2 A sync buck, logic & sense |
| **3.3 V LDO** | ME6211C33M5G-N | 1 | 0.5 A, MCU supply |
| **Hot-Swap / UVLO** | LM5069MMX-2 | 1 | Input protection, 9 V–26.5 V window |
| **ORing Controller** | LM5050MKX-1 | 1 | Reverse-current protection |
| **RS485 Transceiver** | SIT3088EEUA | 1 | Half-duplex RS485 |
Key components visible in design:
- **MCU**: STM32F303C8 (ARM Cortex-M4).
- **PWM Switches**: XR30N06D (for H-bridge).
- **Gate Driver**: LM2103 (for driving gate signals).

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

Ref

https://enpeicv.com/forum.php?mod=viewthread&tid=1190&extra=page%3D1