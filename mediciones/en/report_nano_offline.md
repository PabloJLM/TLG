# Firmware test report

Board: `LV,AVR,3.0.0,-,NANO,7,2,6,0,3,2,2`. Port COM6 at 115200 baud. Windows-10-10.0.26200-SP0. Date: 2026-11-25.

## Summary

- Protocol: 61 of 62 checks passed.
- Analog read latency: median 2.71 ms, p99 6.14 ms.
- Read rate: 313 readings/s with one channel and 326/s in total with 6 channels.
- Failures: 0 in 30000 commands (95 % upper bound: 1.0e-04).

## Protocol

| Group | Passed | Total |
|---|---|---|
| Identity | 2 | 2 |
| Digital outputs | 5 | 5 |
| Digital inputs | 8 | 8 |
| Analog inputs | 7 | 7 |
| Analog output (DAC) | 4 | 4 |
| PWM | 10 | 10 |
| Servo | 8 | 8 |
| NeoPixel | 9 | 9 |
| LCD | 1 | 1 |
| Function generator | 1 | 1 |
| WiFi and FTP | 3 | 4 |
| Robustness | 3 | 3 |

Failed:

| Test | Sent | Received |
|---|---|---|
| WiFi and FTP: C1 on the base variant should answer only XX, but its parameters are read as commands | `c1 03 08 ...` | `XXAAXXXXXXXXXX` |

## Speed

3 runs; the port is reopened in each one. Latency with 1000 commands per type.

| Command | Median (ms) | Median per run (ms) | p99 (ms) | Maximum (ms) | Failures |
|---|---|---|---|---|---|
| Ping | 1.83 | 1.83 - 1.83 | 5.65 | 7.0 | 0 |
| Digital output write | 2.03 | 2.02 - 2.04 | 5.59 | 8.9 | 0 |
| Analog input read | 2.71 | 2.68 - 2.76 | 6.14 | 8.6 | 0 |

![Latency](../figures/latency/nano_offline.png)

| Channels | Readings/s in total | Range across runs | Per channel | Spread between readings (ms) |
|---|---|---|---|---|
| 1 | 313 | 311 - 315 | 313 | 0.99 |
| 2 | 317 | 316 - 319 | 159 | 0.94 |
| 4 | 316 | 311 - 320 | 79 | 0.99 |
| 6 | 326 | 316 - 343 | 54 | 0.90 |

![Rate](../figures/rate/nano_offline.png)

## What it does not cover

- It only checks the board responses. It does not check that the LED, servo, strip or display react.
- It does not validate the accuracy of analog readings or that a written value is the one read back.
- It measures from Python. The latency from LabVIEW is not measured.
- One board, one cable and one computer.
