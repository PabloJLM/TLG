# Firmware test report

Board: `LV,AVR,3.0.0,-,UNO,7,2,4,0,3,2,2`. Port COM5 at 115200 baud. Windows-10-10.0.26200-SP0. Date: 2026-11-25.

## Summary

- Protocol: 59 of 60 checks passed.
- Analog read latency: median 4.07 ms, p99 7.45 ms.
- Read rate: 239 readings/s with one channel and 238/s in total with 4 channels.
- Failures: 0 in 30000 commands (95 % upper bound: 1.0e-04).

## Protocol

| Group | Passed | Total |
|---|---|---|
| Identity | 2 | 2 |
| Digital outputs | 5 | 5 |
| Digital inputs | 8 | 8 |
| Analog inputs | 5 | 5 |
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
| Ping | 4.02 | 4.01 - 4.03 | 6.54 | 8.7 | 0 |
| Digital output write | 4.03 | 4.03 - 4.04 | 6.66 | 10.1 | 0 |
| Analog input read | 4.07 | 4.06 - 4.10 | 7.45 | 9.0 | 0 |

![Latency](../figures/latency/uno_offline.png)

| Channels | Readings/s in total | Range across runs | Per channel | Spread between readings (ms) |
|---|---|---|---|---|
| 1 | 239 | 233 - 243 | 239 | 0.77 |
| 2 | 238 | 229 - 244 | 119 | 0.81 |
| 4 | 238 | 231 - 242 | 59 | 0.89 |

![Rate](../figures/rate/uno_offline.png)

## What it does not cover

- It only checks the board responses. It does not check that the LED, servo, strip or display react.
- It does not validate the accuracy of analog readings or that a written value is the one read back.
- It measures from Python. The latency from LabVIEW is not measured.
- One board, one cable and one computer.
