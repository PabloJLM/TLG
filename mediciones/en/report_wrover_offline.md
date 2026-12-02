# Firmware test report

Board: `LV,ESP32,3.0.0,-,ESP32-U,10,3,6,1,2,2,2`. Port COM6 at 115200 baud. Windows-10-10.0.26200-SP0. Date: 2026-11-24.

## Summary

- Protocol: 75 of 76 checks passed.
- Analog read latency: median 2.62 ms, p99 3.19 ms.
- Read rate: 370 readings/s with one channel and 346/s in total with 6 channels.
- Failures: 0 in 30000 commands (95 % upper bound: 1.0e-04).

## Protocol

| Group | Passed | Total |
|---|---|---|
| Identity | 2 | 2 |
| Digital outputs | 7 | 7 |
| Digital inputs | 11 | 11 |
| Analog inputs | 7 | 7 |
| Analog output (DAC) | 4 | 4 |
| PWM | 7 | 7 |
| Servo | 8 | 8 |
| NeoPixel | 9 | 9 |
| LCD | 1 | 1 |
| Function generator | 13 | 13 |
| WiFi and FTP | 3 | 4 |
| Robustness | 3 | 3 |

Failed:

| Test | Sent | Received |
|---|---|---|
| WiFi and FTP: C1 on the base variant should answer only XX, but its parameters are read as commands | `c1 03 08 ...` | `XXAAXXXXXXXXXXXXXXXXXX` |

## Speed

3 runs; the port is reopened in each one. Latency with 1000 commands per type.

| Command | Median (ms) | Median per run (ms) | p99 (ms) | Maximum (ms) | Failures |
|---|---|---|---|---|---|
| Ping | 1.91 | 1.88 - 1.97 | 3.39 | 4.5 | 0 |
| Digital output write | 2.18 | 2.17 - 2.18 | 2.70 | 4.7 | 0 |
| Analog input read | 2.62 | 2.55 - 2.75 | 3.19 | 5.9 | 0 |

![Latency](../figures/latency/wrover_offline.png)

| Channels | Readings/s in total | Range across runs | Per channel | Spread between readings (ms) |
|---|---|---|---|---|
| 1 | 370 | 364 - 375 | 370 | 0.27 |
| 2 | 366 | 362 - 369 | 183 | 0.25 |
| 4 | 342 | 339 - 344 | 85 | 0.30 |
| 6 | 346 | 345 - 346 | 58 | 0.26 |

![Rate](../figures/rate/wrover_offline.png)

## What it does not cover

- It only checks the board responses. It does not check that the LED, servo, strip or display react.
- It does not validate the accuracy of analog readings or that a written value is the one read back.
- It measures from Python. The latency from LabVIEW is not measured.
- One board, one cable and one computer.
