# Automated Multi-Channel Impedance Spectroscopy

An integrated hardware–software system for automatically measuring complex
impedance across 14 physical nodes at multiple frequencies. A custom KiCad PCB
with two ADG1206 multiplexers routes the selected nodes under Arduino Mega 2560
control. Python coordinates switching and acquisition with a Digilent Analog
Discovery 2 (AD2). Fourteen nodes yield 91 unique unordered pairs.

> **Review status:** code is statically validated but not re-tested on hardware.
> The included no-load subset and figure require publication/IP approval before
> this repository is made public. No license has been selected.

## Experimental setup

![Experimental setup](media/experiment_setup.png)

The setup combines a dual ±5 V supply, two ADG1206 multiplexers, an Arduino Mega
2560, and an Analog Discovery 2. The sensor matrix region is represented by a
schematic network with upper, middle, and lower interconnection paths. The AD2
provides excitation and acquisition, the Arduino controls both MUX address
buses, and Python sequences switching and measurement.

## System architecture

Python talks to the AD2 over the WaveForms SDK and sends physical node numbers to
Arduino over USB serial. See [the architecture notes](docs/system_architecture.md)
and [software-derived mapping](docs/node_mapping.md). The installed multiplexers
are confirmed as ADG1206 devices. Their low off capacitance was a design-selection
criterion: the Analog Devices data sheet specifies typical 1.5 pF source-off and
11 pF drain-off capacitance at 1 MHz under its ±15 V test conditions.

## Custom Multiplexer PCB & Hardware Design

The two-layer PCB carries two ADG1206BRUZ-REEL7 multiplexers and a 100 kΩ
reference resistor. The Arduino drives both multiplexer address buses, and the
AD2 provides excitation and measures the selected path through the PCB.

![Annotated multiplexer PCB showing J1, J2, and J4](hardware/figures/pcb_connector_pinout.png)

![System wiring for the PC, Arduino, AD2, multiplexer PCB, sensor network, and external supply](hardware/figures/system_wiring.svg)

- [Hardware guide](hardware/README.md) for fabrication, assembly, and operation
- [KiCad sources](hardware/kicad/) and [Gerber and drill archive](hardware/fabrication/Fabrication_100k.zip)
- [Bill of materials](hardware/bom.csv) and [connector pinout](hardware/connector_pinout.md)

## Sensor network and node selection

Every physical node can serve as either terminal via the corresponding MUX.
Fourteen nodes provide 91 unique unordered measurement pairs. Commands use
ascending node identifiers, for example `N3,9\n`; raw MUX channels are internal
to firmware. A separate sensor-layout photograph is intentionally not included.

## Example no-load impedance spectrum

![No-load impedance spectrum](media/no_load_impedance_spectrum.png)

Representative genuine no-load impedance spectra measured between node pairs
(2,3), (2,7), and (2,9). The upper panel shows impedance magnitude, while the
lower panel shows phase across the ten measured frequencies. No smoothing or
interpolation was applied; the figure demonstrates acquisition output, not
accuracy or uncertainty.

## Measurement workflow

1. Open the Arduino serial port and first WaveForms device.
2. Configure impedance mode 0, 100 kΩ reference, 5 V excitation, 0 V offset,
   and 64 measurement periods.
3. Send `N<master>,<slave>\n` and wait 15 ms.
4. Sweep ten ascending log-spaced frequencies from 1 kHz to 1 MHz.
5. At each frequency discard one completed acquisition and record the second.
6. Save actual frequency, complex impedance, magnitude, phase, and status to CSV.

## Software and output

`acquisition/impedance_acquisition.py` performs acquisition; firmware lives in
`firmware/multiplexer_controller.ino`. Output impedance is in ohms, phase in
degrees and radians, and frequency in hertz. Real and imaginary components use
the measured magnitude and phase without compensation.

## Installation

Install Digilent WaveForms (including its SDK/runtime), Python 3.10+, and the
Arduino IDE. Then:

```console
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Upload the firmware to an Arduino Mega only after confirming pins, MUX part,
enable polarity, and wiring.

## Usage

Measure all 91 pairs on the original Windows port:

```console
python acquisition/impedance_acquisition.py --port COM4
```

Measure selected physical pairs and choose an output file:

```console
python acquisition/impedance_acquisition.py --port COM4 --pair 3,9 --pair 7,8 --output measurements/test.csv
```

Reproduce the figure from the checked-in example:

```console
python scripts/plot_no_load_spectrum.py
```

## Technical highlights

- Automated WaveForms instrumentation and dual-MUX routing
- Consistent Python–Arduino newline-delimited serial protocol
- Full 91-pair and configurable subset acquisition
- Multi-frequency magnitude/phase and complex impedance export
- Provenance-tracked, reproducible measured-data visualization

## Repository structure

- [`acquisition/`](acquisition/) — Python acquisition and WaveForms control
- [`firmware/`](firmware/) — Arduino Mega multiplexer controller
- [`hardware/`](hardware/) — hardware guide, KiCad sources, fabrication archive, BOM, pinout, and figures
- [`docs/`](docs/) — system architecture, node mapping, and extraction audit
- [`examples/`](examples/) — no-load measurement data
- [`scripts/`](scripts/) — example data extraction and plotting
- [`media/`](media/) — experimental setup photograph and impedance spectrum

## Limitations and publication safety

No hardware re-test, Arduino compilation, calibration validation, or uncertainty
analysis was performed during extraction. Success commands are not acknowledged
by firmware. Settling times need bench validation. Review the
[extraction audit](docs/EXTRACTION_AUDIT.md) and obtain
institutional/colleague permission for code and data before publication.

## License

No license has been selected. All rights remain with their respective owners
until provenance and redistribution rights are reviewed.
