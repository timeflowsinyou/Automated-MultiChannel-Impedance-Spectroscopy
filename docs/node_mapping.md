# Physical node mapping

The firmware computes each address as `physical_node - 1` for both address
buses. This is software-derived evidence, not an independent wiring inspection.

| Physical node | Master MUX channel | Slave MUX channel |
|---:|---:|---:|
| 1 | 0 | 0 |
| 2 | 1 | 1 |
| 3 | 2 | 2 |
| 4 | 3 | 3 |
| 5 | 4 | 4 |
| 6 | 5 | 5 |
| 7 | 6 | 6 |
| 8 | 7 | 7 |
| 9 | 8 | 8 |
| 10 | 9 | 9 |
| 11 | 10 | 10 |
| 12 | 11 | 11 |
| 13 | 12 | 12 |
| 14 | 13 | 13 |

The source sketch calls the devices **ADG1406**, while the project description
calls them **ADG1206**. Both are 16:1 multiplexers with four address inputs, but
the fitted part number, enable polarity, and physical wiring must be confirmed
before publication or hardware use. The extracted code preserves source GPIOs:
master enable 25, master A0–A3 27/29/31/33; slave enable 35, slave A0–A3
37/39/41/43. Both enable outputs are driven HIGH in the source.
