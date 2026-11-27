# Hardware

The system uses a two-layer PCB with two ADG1206BRUZ-REEL7 analog multiplexers. An Arduino Mega 2560 selects two of the 14 sensor nodes. A Digilent Analog Discovery 2 (AD2) excites the selected path and measures its impedance using the on-board reference resistor.

## Required equipment

- PC with Python, the Digilent WaveForms SDK, and Arduino upload tools
- Arduino Mega 2560 and Digilent Analog Discovery 2, each with a USB cable
- Assembled multiplexer PCB and a sensor network with 14 accessible nodes
- External dual ±5 V supply, breadboard, and hookup leads

![Experimental setup with the external dual ±5 V supply](../media/experiment_setup.png)

The external supply powers the PCB. The Arduino receives power from its USB connection, and the AD2 V+ and V− leads are unused for PCB power.

## PCB design and fabrication

Open the [KiCad project](kicad/Channel16vs16_caps.kicad_pro) to inspect the [schematic source](kicad/Channel16vs16_caps.kicad_sch) and [PCB source](kicad/Channel16vs16_caps.kicad_pcb). The [schematic PDF](figures/schematic.pdf) and [PCB layout image](figures/pcb_layout.png) provide reference views.

For fabrication, preview the [Gerber and drill archive](fabrication/Fabrication_100k.zip) as a two-layer board. Check the board outline, front and back copper, mask and silkscreen, and plated and non-plated drill files in the fabricator's viewer before ordering. The archive's job file specifies 1.6 mm board thickness and leaves the revision unspecified (`rev?`). Local checks matched the board outline and all 102 plated drill coordinates, covering 66 vias and 36 component pads. The non-plated drill file contains zero hits. A full comparison of plotted layers and drill diameters remains pending. The fabrication finish is unspecified.

## Assembly

Use the [BOM](bom.csv) for footprint and quantity details.

1. Install both ADG1206BRUZ-REEL7 devices (S1 and S2), aligning each package's Pin 1 with the corresponding PCB pad. Use the part number in the BOM for procurement. Legacy KiCad supplier links point to ADG1406.
2. Fit C2–C5 with 100 nF capacitors. Leave C1 open (DNP). Fit the 100 kΩ reference resistor at R1 using the PCB's two-pin socket footprint.
3. Fit J1, J2, and J4. Check solder joints, package orientation, and connector Pin 1 markings before attaching cables.

R1 tolerance and power rating, C2–C5 voltage rating and dielectric, and connector ordering part numbers are unspecified.

## Wiring

Use the [connector pinout](connector_pinout.md) for all J1, J2, and J4 pin assignments and the [annotated PCB top view](figures/pcb_connector_pinout.png) to locate the pads. In that view, J2 runs from Pin 20 on the left to Pin 1 on the right.

![Complete wiring for the PC, AD2, Arduino, multiplexer PCB, sensor nodes, and dual supply](figures/system_wiring.png)

[Scalable wiring diagram](figures/system_wiring.svg)

With power off, connect the sensor nodes and Arduino control lines using the pinout. Use the breadboard to join W1 and Scope 1+ at J1 Pin 1, and connect Scope 2+ to J2 Pin 4. Preserve the experimental setup with Scope 1− and Scope 2− externally open. The AD2 input-reference requirements for this configuration remain unresolved.

Connect the supply's +5 V to J2 Pin 3, −5 V to J2 Pin 2, and common to J2 Pin 1. The breadboard common-ground junction ties the supply common, AD2 ground, Arduino ground, and PCB ground together.

## Firmware, power-up, and operation

1. Select **Arduino Mega 2560** in the Arduino IDE and upload the [multiplexer controller](../firmware/multiplexer_controller.ino) over USB. The firmware uses 115200 baud and selects nodes 1 and 2 at startup.
2. Before enabling the dual supply, check both rail polarities, continuity of the common-ground connections, and absence of shorts between the rails and ground. Apply the external rails and confirm +5 V and −5 V relative to PCB ground.
3. Connect the AD2 to the PC. The [acquisition program](../acquisition/impedance_acquisition.py) sets WaveForms SDK impedance mode `0` for the DUT-before-reference topology, with a 100 kΩ reference, 5 V excitation amplitude, 0 V offset, and 64 periods. Its default sweep is ten logarithmically spaced points from 1 kHz to 1 MHz.
4. From the repository root, run a single pair first and check the CSV status before starting a full sweep. Substitute your Arduino's serial port for `COM4`.

   ```console
   python acquisition/impedance_acquisition.py --port COM4 --pair 3,9
   ```

5. Stop acquisition and disable the external supply before changing wiring.
