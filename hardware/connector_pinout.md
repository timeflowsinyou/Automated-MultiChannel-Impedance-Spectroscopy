# Multiplexer PCB connector pinout

Use the original pad numbers in the [KiCad PCB](kicad/Channel16vs16_caps.kicad_pcb).
The KiCad component references **S1** and **S2** identify the two ADG1206
devices. S1 is MUX 0 (Master), and S2 is MUX 1 (Slave). Channel labels
`S1` through `S16` identify analog inputs on each device. Each pair of
same-numbered channel inputs shares one J2 pin.

![Annotated PCB top view showing all J1, J2, and J4 pin numbers and signals](figures/pcb_connector_pinout.png)

## J1 — Excitation and ground

| KiCad pin | PCB signal | External connection |
|---:|---|---|
| 1 | `AC+`, Master common drain D | AD2 W1 and Scope 1+ share this point. |
| 2 | GND | AD2 GND and system common ground. |

## J2 — Sensor nodes, sense input, and power

In the [PCB top view](figures/pcb_layout.png), the pins run from **Pin 20
on the left to Pin 1 on the right**. Pin 1 has the square identification pad.

| KiCad pin | Signal | External connection |
|---:|---|---|
| 20 | S8 | Node 8 |
| 19 | S7 | Node 7 |
| 18 | S6 | Node 6 |
| 17 | S5 | Node 5 |
| 16 | S4 | Node 4 |
| 15 | S3 | Node 3 |
| 14 | S2 | Node 2 |
| 13 | S1 | Node 1 |
| 12 | S9 | Node 9 |
| 11 | S10 | Node 10 |
| 10 | S11 | Node 11 |
| 9 | S12 | Node 12 |
| 8 | S13 | Node 13 |
| 7 | S14 | Node 14 |
| 6 | S15 | Unused externally |
| 5 | S16 | Unused externally |
| 4 | D_1 | Slave common drain and R1 junction. Connect AD2 Scope 2+. |
| 3 | +5 V | External dual supply, positive rail |
| 2 | −5 V | External dual supply, negative rail |
| 1 | GND | Common ground |

Firmware encodes Node N as address N − 1 on both MUXes, with A0 as the
least significant bit. External nodes 1–14 connect to channels S1–S14.

## J4 — Arduino Mega 2560 control

| KiCad pin | Signal | Arduino Mega GPIO |
|---:|---|---:|
| 1 | `EN_0` | 25 |
| 2 | `A0_0` | 27 |
| 3 | `A1_0` | 29 |
| 4 | `A2_0` | 31 |
| 5 | `A3_0` | 33 |
| 6 | `EN_1` | 35 |
| 7 | `A0_1` | 37 |
| 8 | `A1_1` | 39 |
| 9 | `A2_1` | 41 |
| 10 | `A3_1` | 43 |

The [firmware](../firmware/multiplexer_controller.ino) drives both EN lines
HIGH during setup. Arduino power is supplied separately by USB.

## AD2 impedance measurement and power

![Complete system wiring diagram](figures/system_wiring.png)

[Open the scalable SVG wiring diagram](figures/system_wiring.svg).

The [existing experimental setup image](../media/experiment_setup.png)
shows the external dual ±5 V supply. Connect its positive rail to J2 Pin 3,
its negative rail to J2 Pin 2, and its common to J2 Pin 1. The AD2, Arduino
Mega, PCB, and supply share a common ground through the setup's breadboard
junctions. AD2 V+ and V− are unused for PCB power.

The confirmed wiring shares W1 and Scope 1+ at J1 Pin 1 and connects
Scope 2+ to J2 Pin 4. The board's 100 kΩ reference resistor R1 connects
J2 Pin 4 to ground. The [acquisition code](../acquisition/impedance_acquisition.py#L74)
uses WaveForms SDK impedance mode `0`, which corresponds to
`W1–C1–DUT–C2–Rref–GND` (C1 and C2 here denote scope channels).

**Open verification item:** Scope 1− and Scope 2− have no external
connections in the confirmed setup. The input-reference conditions for
reproducing this configuration remain to be verified on the AD2.
