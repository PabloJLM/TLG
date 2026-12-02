# Board comparison, LV_ESP32 firmware 3.0.0

Measured on 24 and 25 November 2026 with `tools/medir.py`, from Python on Windows 11, at 115200 baud. Each board: 3 runs, 1000 commands per type for latency, 10 s per rate test and 10 000 commands per run for failures. The details of each board are in its own report.

## Summary

- All five configurations pass every protocol check except one known limitation each (see Findings).
- No communication failure in 150 000 commands (30 000 per board).
- The Nano ESP32 is the fastest: 0.78 ms per analog read and about 1170 readings/s. The Uno is the slowest: 4.07 ms and about 240 readings/s.
- Speed is set mainly by the board's USB chip, not by the microcontroller: the Nano and the Uno share the same microcontroller and the Nano answers twice as fast; the Nano and the Wrover share the same USB chip and have almost the same latency.

## Overview

| Board | Variant | USB chip | Protocol | Analog read, median (ms) | p99 (ms) | Readings/s, 1 channel | Failures |
|---|---|---|---|---|---|---|---|
| Nano ESP32 | base | native USB | 66 / 67 | 0.78 | 2.67 | 1169 | 0 / 30 000 |
| ESP32 Wrover | base | CH340 | 75 / 76 | 2.62 | 3.19 | 370 | 0 / 30 000 |
| ESP32 Wrover | ONLINE | CH340 | 68 / 69 | 2.69 | 4.89 | 344 | 0 / 30 000 |
| Arduino Nano | base | CH340 | 61 / 62 | 2.71 | 6.14 | 313 | 0 / 30 000 |
| Arduino Uno R3 | base | ATmega16U2 | 59 / 60 | 4.07 | 7.45 | 239 | 0 / 30 000 |

With zero failures in 30 000 commands, the 95 % upper bound of the failure rate is 1 × 10⁻⁴ per board.

## Latency

Median round-trip time in ms (p99 in parentheses).

| Board | Ping | Digital output write | Analog input read |
|---|---|---|---|
| Nano ESP32 | 0.28 (0.88) | 0.34 (1.22) | 0.78 (2.67) |
| ESP32 Wrover | 1.91 (3.39) | 2.18 (2.70) | 2.62 (3.19) |
| ESP32 Wrover ONLINE | 1.89 (4.34) | 2.27 (4.69) | 2.69 (4.89) |
| Arduino Nano | 1.83 (5.65) | 2.03 (5.59) | 2.71 (6.14) |
| Arduino Uno R3 | 4.02 (6.54) | 4.03 (6.66) | 4.07 (7.45) |

![Latency by board](../figures/comparison/latency.png)

## Read rate

Total analog readings per second, reading channels in sequence. The total rate barely changes with the number of channels: it is shared among them.

| Board | 1 channel | 2 channels | 4 channels | 6 channels |
|---|---|---|---|---|
| Nano ESP32 | 1169 | 1178 | 1148 | 1153 |
| ESP32 Wrover | 370 | 366 | 342 | 346 |
| ESP32 Wrover ONLINE | 344 | 344 | 317 | 321 |
| Arduino Nano | 313 | 317 | 316 | 326 |
| Arduino Uno R3 | 239 | 238 | 238 | - |

![Rate by board](../figures/comparison/rate.png)

## Findings

1. **`C1` on the base variant (every base board).** It answers `XX`, but its parameter bytes are read as new commands. Confirm the variant with `EF` before sending WiFi or FTP commands.
2. **`C4` on the ONLINE variant.** If WiFi was never connected, the board sends a system error line before the `AA`. Documented in the wiki as a known limitation.
3. **First LCD write.** It takes about 1.08 s after the board boots, because of a `delay(1000)` inside the `LiquidCrystal_I2C` library. With a 1 s timeout that first write fails. On the Uno and the Nano it happens every time the port is opened, because they reset when it opens.
4. **ONLINE versus base on the Wrover.** With WiFi off the median is the same, but the p99 rises from 3.19 to 4.89 ms and the rate drops by 7 %.

## What it does not cover

- The Nucleo F303K8 is not measured.
- The ONLINE variant was measured with WiFi off; with WiFi connected or FTP active it is not measured.
- Only the board responses are checked, not the physical effect or the accuracy of the readings.
- Measured from Python; LabVIEW is not measured. One computer only.
- The USB chip explanation comes from comparing boards; separating the firmware time needs the logic analyzer.

## Per-board reports

[Nano ESP32](report_nano_esp32_offline.md) · [Wrover](report_wrover_offline.md) · [Wrover ONLINE](report_wrover_online.md) · [Nano](report_nano_offline.md) · [Uno](report_uno_offline.md)
