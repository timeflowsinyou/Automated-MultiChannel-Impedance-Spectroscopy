# System architecture

```mermaid
flowchart TD
  P[Python controller] -->|WaveForms SDK / USB| A[Analog Discovery 2]
  P -->|115200-baud USB serial| U[Arduino Mega]
  U -->|enable + A0..A3| M[Master-side 16:1 MUX]
  U -->|enable + A0..A3| S[Slave-side 16:1 MUX]
  M --> N[14-node sensor network]
  S --> N
  A -->|excitation and two-channel impedance acquisition| N
```

This is a functional diagram, not a verified circuit schematic. Python sends
physical nodes, never raw MUX addresses. Arduino maps each node to a zero-based
channel and drives two independent four-bit address buses. The successful
command has no acknowledgement; Python therefore waits 15 ms after writing it.

For acquisition, WaveForms opens the first device, selects impedance mode 0
(`W1-C1-DUT-C2-R-GND` per source comment), sets a 100 kΩ reference, 5 V
amplitude, zero offset, and 64 periods. At each frequency it completes and
discards one capture, then records magnitude and phase from the second. The
complex value is reconstructed as `Z = |Z| (cos(phi) + j sin(phi))`.

The frequency grid is ten ascending logarithmic points from 1 kHz through
1 MHz. The node traversal is clockwise `1..7,14..8`; combinations preserve this
measurement order while the serial command uses ascending physical identifiers.
