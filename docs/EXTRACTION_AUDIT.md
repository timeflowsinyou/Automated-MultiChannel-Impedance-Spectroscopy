# Extraction audit

## Sources and selection

- Primary Python: `D:\IEEE_TIM_InsituLive\Live_Measurement\measure_91pairs_10freq.py`
  (SHA-256 `825641880A1132859EB9057D0D73B90CB599A013D255D5869D6D0671C37C24E7`).
- Earlier reference: `D:\IEEE_TIM_InsituLive\Live_Measurement\Impedance_AD2_singleFreq_16channels_14nodes_1by1.py`
  (SHA-256 `2B33E16689AF4D5F1BC4A56FAB7D967EDDA9B58FF18658A52A100A6DB304BFF5`).
- Firmware: `D:\IEEE_TIM_InsituLive\Live_Measurement\RPA_Home_MUX2_16channels_with_singlepair_copy_20261115104228.ino`
  (SHA-256 `2A110318FCE756263A482E75335BCFA0B25EB3C9789897C617B43881ED644FE9`).
- WaveForms constants: `D:\IEEE_TIM_InsituLive\Live_Measurement\dwfconstants.py`;
  SHA-256 `5426E0E8B04A05D9A7A57473FFD3731288CA68E51BA45880070521C260481B62`;
  magnitude enum 0 and phase enum 1 were copied as local ctypes values.

The first Python file was selected because it is a focused acquisition-only
implementation matching the genuine 2026-11-05 multi-frequency data. The older
file contains research compensation, simulation, fitting, and ML dependencies
and was used only to corroborate the `Nn,n\n` protocol and hardware settings.

## Preserved behavior

- First WaveForms device, auto-configure 3, impedance mode 0.
- 100 kΩ reference, 5 V amplitude, 0 V offset, 64 periods.
- Ten ascending log-spaced frequencies from 1 kHz to 1 MHz.
- 91 unique pairs in clockwise-node combination order.
- `N<lower>,<higher>\n`, 115200 baud, 15 ms MUX delay.
- One dummy and one recorded acquisition; 10 ms frequency delay; two-second
  status timeout with 5 ms polling.
- Immediate CSV flush and explicit per-record errors.

## Changes and removals

The GUI and absolute output path were replaced by command-line arguments and
repository-relative defaults. CSV now includes Cartesian complex components,
reproducibly derived from the source magnitude and radian phase; no calibration,
compensation, smoothing, or interpolation was added. Input validation is limited
to physical nodes 1–14; the original sketch accepted 1–16 despite only 14 nodes
being described. Research reconstruction, compensation, simulation, fitting,
and ML code were not copied. Personal author metadata and equipment identifiers
were omitted.

## Protocol and mapping evidence

Firmware reads through newline, requires prefix `N` and a comma, and (originally)
accepts `1 <= nodeX < nodeY <= 16`. It computes `channel = node - 1` identically
for both MUXes and drives A0 first (least significant bit). There is no success
acknowledgement; invalid input returns `ERROR`. The public firmware restricts the
same protocol to 14 physical nodes. GPIO evidence is listed in `node_mapping.md`.

## Example data provenance and conversion

Source: `D:\IEEE_TIM_related\Data\MultiFrequency_Measurements\2026_11_05\2026_11_05-09_31_51_581738_noloads_sweep001_91pairs_10freq.txt`,
SHA-256 `945F1CDD9A07A1A6348C14877AF84261932224DBD5A1018E90F0214E9402D193`.
It contains 910/910 `OK` records, condition `noloads`, 91 pairs, and ten actual
frequencies. The updated example selects pairs 2–3, 2–7, and 2–9: ten original
frequency points per pair and 30 exported CSV records. Magnitude and phase are
copied without alteration. Cartesian components are reproducibly derived as
`Re(Z) = |Z| cos(phi)` and `Im(Z) = |Z| sin(phi)` using the recorded radian phase.
`scripts/extract_no_load_example.py` reproduces the CSV; the plot script
reproduces the PNG. These are genuine records from the source acquisition, not
synthetic data. No smoothing, interpolation, normalization, or compensation was
applied, and the source file does not mark the readings as calibrated.

## Validation and unresolved risks

Python syntax, CLI help/import behavior, record counts, complex-value
consistency, and deterministic plot reproduction were checked in a local
repository virtual environment. The PNG SHA-256 was identical on two successive
runs (`144C0FE8511662E4AC8FDA9252BDDF6C7E5AABCD8841D0EFAEF90439913015CC`).
No sensitive-token pattern was found in repository files. `arduino-cli` was not
available, so Arduino compilation and hardware operation were not performed.
The 15 ms MUX and 10 ms frequency delays carry
source comments requiring bench verification. The user has confirmed that the
installed devices are ADG1206, selected for low off capacitance. Analog Devices'
Rev. C data sheet specifies typical `C_S(off) = 1.5 pF` and ADG1206
`C_D(off) = 11 pF` at 1 MHz under its ±15 V test conditions. The original
firmware nevertheless says ADG1406 in its header comment; that source-code
identification discrepancy remains documented and was not silently rewritten.
Wiring, enable polarity, measurement accuracy, data ownership,
participant/colleague consent, institutional IP, and redistribution permission
remain manual-review items. No license is assigned.
