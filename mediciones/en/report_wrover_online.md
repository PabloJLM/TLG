# Firmware test report

Board: `LV,ESP32-ONLINE,3.0.0,80:F3:DA:57:A9:58,ESP32-U,8,1,6,1,2,2,2`. Port COM6 at 115200 baud. Windows-10-10.0.26200-SP0. Date: 2026-11-25.

## Summary

- Protocol: 68 of 69 checks passed.
- Analog read latency: median 2.69 ms, p99 4.89 ms.
- Read rate: 344 readings/s with one channel and 321/s in total with 6 channels.
- Failures: 0 in 30000 commands (95 % upper bound: 1.0e-04).

## Protocol

| Group | Passed | Total |
|---|---|---|
| Identity | 2 | 2 |
| Digital outputs | 3 | 3 |
| Digital inputs | 9 | 9 |
| Analog inputs | 7 | 7 |
| Analog output (DAC) | 4 | 4 |
| PWM | 7 | 7 |
| Servo | 8 | 8 |
| NeoPixel | 9 | 9 |
| LCD | 1 | 1 |
| Function generator | 13 | 13 |
| WiFi and FTP | 2 | 3 |
| Robustness | 3 | 3 |

Failed:

| Test | Sent | Received |
|---|---|---|
| WiFi and FTP: disconnect while WiFi is not connected (C4) | `c4` | `[ (+extra)` |

## Speed

3 runs; the port is reopened in each one. Latency with 1000 commands per type.

| Command | Median (ms) | Median per run (ms) | p99 (ms) | Maximum (ms) | Failures |
|---|---|---|---|---|---|
| Ping | 1.89 | 1.88 - 1.93 | 4.34 | 7.3 | 0 |
| Digital output write | 2.27 | 2.24 - 2.29 | 4.69 | 6.9 | 0 |
| Analog input read | 2.69 | 2.60 - 2.81 | 4.89 | 6.7 | 0 |

![Latency](../figures/latency/wrover_online.png)

| Channels | Readings/s in total | Range across runs | Per channel | Spread between readings (ms) |
|---|---|---|---|---|
| 1 | 344 | 321 - 364 | 344 | 0.58 |
| 2 | 344 | 332 - 352 | 172 | 0.49 |
| 4 | 317 | 307 - 327 | 79 | 0.66 |
| 6 | 321 | 312 - 328 | 53 | 0.63 |

![Rate](../figures/rate/wrover_online.png)

## What it does not cover

- It only checks the board responses. It does not check that the LED, servo, strip or display react.
- It does not validate the accuracy of analog readings or that a written value is the one read back.
- It measures from Python. The latency from LabVIEW is not measured.
- One board, one cable and one computer.
