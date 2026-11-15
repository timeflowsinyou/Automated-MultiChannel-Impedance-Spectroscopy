"""Automated 14-node impedance acquisition using AD2 and Arduino MUX control.

This is a portable extraction of measure_91pairs_10freq.py. It preserves the
original WaveForms configuration, clockwise pair order, serial command, dummy
capture, and frequency ordering. Hardware execution has not been re-tested.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
import time
from ctypes import byref, c_byte, c_double, c_int, create_string_buffer, cdll
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

import serial

DWF_IMPEDANCE_MAGNITUDE = c_int(0)
DWF_IMPEDANCE_PHASE = c_int(1)
CLOCKWISE_NODES = list(range(1, 8)) + list(range(14, 7, -1))
ALL_PAIRS = [(CLOCKWISE_NODES[i], CLOCKWISE_NODES[j])
             for i in range(13) for j in range(i + 1, 14)]


@dataclass(frozen=True)
class Config:
    port: str = "COM4"
    baud: int = 115200
    reference_ohm: float = 100_000.0
    amplitude_v: float = 5.0
    offset_v: float = 0.0
    periods: int = 64
    mux_settle_s: float = 0.015
    frequency_settle_s: float = 0.01
    status_timeout_s: float = 2.0
    status_poll_s: float = 0.005
    frequencies_hz: tuple[float, ...] = tuple(
        1000.0 * 1000.0 ** (i / 9) for i in range(10)
    )


FIELDS = ["timestamp", "pair_index", "master_node", "slave_node",
          "requested_frequency_hz", "actual_frequency_hz",
          "impedance_real_ohm", "impedance_imag_ohm",
          "impedance_magnitude_ohm", "phase_deg", "phase_rad", "status"]


def check_dwf(dwf, operation: str, *args) -> None:
    if not getattr(dwf, operation)(*args):
        message = create_string_buffer(512)
        dwf.FDwfGetLastErrorMsg(message)
        raise RuntimeError(f"{operation}: {message.value.decode(errors='replace')}")


def load_dwf():
    names = ["dwf.dll"] if sys.platform.startswith("win") else (
        ["/Library/Frameworks/dwf.framework/dwf"] if sys.platform == "darwin"
        else ["libdwf.so"]
    )
    return cdll.LoadLibrary(names[0])


def open_ad2(dwf, config: Config) -> c_int:
    handle = c_int()
    check_dwf(dwf, "FDwfDeviceOpen", c_int(-1), byref(handle))
    if handle.value == 0:
        raise RuntimeError("No WaveForms device opened")
    check_dwf(dwf, "FDwfDeviceAutoConfigureSet", handle, c_int(3))
    check_dwf(dwf, "FDwfAnalogImpedanceReset", handle)
    check_dwf(dwf, "FDwfAnalogImpedanceModeSet", handle, c_int(0))
    check_dwf(dwf, "FDwfAnalogImpedanceReferenceSet", handle, c_double(config.reference_ohm))
    check_dwf(dwf, "FDwfAnalogImpedanceFrequencySet", handle, c_double(config.frequencies_hz[0]))
    check_dwf(dwf, "FDwfAnalogImpedanceAmplitudeSet", handle, c_double(config.amplitude_v))
    check_dwf(dwf, "FDwfAnalogImpedanceOffsetSet", handle, c_double(config.offset_v))
    check_dwf(dwf, "FDwfAnalogImpedancePeriodSet", handle, c_int(config.periods))
    check_dwf(dwf, "FDwfAnalogImpedanceConfigure", handle, c_int(1))
    time.sleep(2.0)
    return handle


def select_pair(controller: serial.Serial, master: int, slave: int, settle_s: float) -> None:
    if not (1 <= master < slave <= 14):
        raise ValueError("pair must be two distinct physical nodes in ascending order (1..14)")
    controller.write(f"N{master},{slave}\n".encode("ascii"))
    controller.flush()
    time.sleep(settle_s)  # Original firmware sends no success acknowledgement.


def acquire_one(dwf, handle: c_int, frequency_hz: float, config: Config):
    check_dwf(dwf, "FDwfAnalogImpedanceFrequencySet", handle, c_double(frequency_hz))
    for _ in range(2):  # Original: discard the first completed acquisition.
        check_dwf(dwf, "FDwfAnalogImpedanceConfigure", handle, c_int(1))
        time.sleep(config.frequency_settle_s)
        state = c_byte()
        deadline = time.monotonic() + config.status_timeout_s
        while time.monotonic() < deadline:
            check_dwf(dwf, "FDwfAnalogImpedanceStatus", handle, byref(state))
            if state.value == 2:
                break
            time.sleep(config.status_poll_s)
        else:
            raise TimeoutError(f"AD2 timeout at {frequency_hz:g} Hz")
    actual, magnitude, phase = c_double(), c_double(), c_double()
    check_dwf(dwf, "FDwfAnalogImpedanceFrequencyGet", handle, byref(actual))
    check_dwf(dwf, "FDwfAnalogImpedanceStatusMeasure", handle,
              DWF_IMPEDANCE_MAGNITUDE, byref(magnitude))
    check_dwf(dwf, "FDwfAnalogImpedanceStatusMeasure", handle,
              DWF_IMPEDANCE_PHASE, byref(phase))
    if magnitude.value <= 0 or not all(map(math.isfinite, (magnitude.value, phase.value))):
        raise ValueError("non-finite or non-positive impedance result")
    value = complex(magnitude.value * math.cos(phase.value),
                    magnitude.value * math.sin(phase.value))
    return actual.value, value, phase.value


def run(output: Path, pairs: Iterable[tuple[int, int]], config: Config) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    dwf, handle, controller = load_dwf(), c_int(), None
    try:
        controller = serial.Serial(config.port, config.baud, timeout=1)
        time.sleep(1.0)
        handle = open_ad2(dwf, config)
        with output.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            for pair_index, (master, slave) in enumerate(pairs, 1):
                select_pair(controller, master, slave, config.mux_settle_s)
                for frequency in config.frequencies_hz:
                    row = dict.fromkeys(FIELDS, "")
                    row.update(timestamp=datetime.now().isoformat(timespec="milliseconds"),
                               pair_index=pair_index, master_node=master,
                               slave_node=slave, requested_frequency_hz=frequency,
                               status="OK")
                    try:
                        actual, z, phase = acquire_one(dwf, handle, frequency, config)
                        row.update(actual_frequency_hz=actual,
                                   impedance_real_ohm=z.real, impedance_imag_ohm=z.imag,
                                   impedance_magnitude_ohm=abs(z),
                                   phase_deg=math.degrees(phase), phase_rad=phase)
                    except (RuntimeError, TimeoutError, ValueError) as exc:
                        row["status"] = f"MEAS_ERROR: {exc}"
                    writer.writerow(row)
                    stream.flush()
    finally:
        if handle.value:
            dwf.FDwfAnalogImpedanceConfigure(handle, c_int(0))
            dwf.FDwfDeviceClose(handle)
        if controller is not None:
            controller.close()


def parse_pair(value: str) -> tuple[int, int]:
    try:
        pair = tuple(sorted(int(v) for v in value.split(",")))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use MASTER,SLAVE (for example 3,9)") from exc
    if len(pair) != 2 or not (1 <= pair[0] < pair[1] <= 14):
        raise argparse.ArgumentTypeError("nodes must be distinct and in the range 1..14")
    return pair


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default="COM4")
    parser.add_argument("--output", type=Path,
                        default=Path("measurements") / f"{datetime.now():%Y%m%d_%H%M%S}.csv")
    parser.add_argument("--pair", action="append", type=parse_pair,
                        help="repeatable physical pair; default is all 91 pairs")
    args = parser.parse_args()
    run(args.output, args.pair or ALL_PAIRS, Config(port=args.port))


if __name__ == "__main__":
    main()
