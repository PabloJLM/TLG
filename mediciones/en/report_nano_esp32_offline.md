# Firmware test report

Board: `LV,ESP32,3.0.0,-,NANO-ESP32,10,3,6,0,3,2,2`. Port COM16 at 115200 baud. Windows-10-10.0.26200-SP0. Date: 2026-11-24.

## Summary

- Protocol: 66 of 67 checks passed.
- Analog read latency: median 0.78 ms, p99 2.67 ms.
- Read rate: 1169 readings/s with one channel and 1153/s in total with 6 channels.
- Failures: 0 in 30000 commands (95 % upper bound: 1.0e-04).

## Protocol

| Group | Passed | Total |
|---|---|---|
| Identity | 2 | 2 |
| Digital outputs | 7 | 7 |
| Digital inputs | 11 | 11 |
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
| WiFi and FTP: C1 on the base variant should answer only XX, but its parameters are read as commands | `c1 03 08 ...` | `XXAAXXXXXXXXXXXXXXXXXX` |

## Speed

3 runs; the port is reopened in each one. Latency with 1000 commands per type.

| Command | Median (ms) | Median per run (ms) | p99 (ms) | Maximum (ms) | Failures |
|---|---|---|---|---|---|
| Ping | 0.28 | 0.26 - 0.30 | 0.88 | 4.1 | 0 |
| Digital output write | 0.34 | 0.33 - 0.35 | 1.22 | 3.6 | 0 |
| Analog input read | 0.78 | 0.77 - 0.78 | 2.67 | 5.2 | 0 |

![Latency](../figures/latency/nano_esp32_offline.png)

| Channels | Readings/s in total | Range across runs | Per channel | Spread between readings (ms) |
|---|---|---|---|---|
| 1 | 1169 | 1143 - 1213 | 1169 | 0.32 |
| 2 | 1178 | 1167 - 1196 | 589 | 0.23 |
| 4 | 1148 | 1115 - 1182 | 287 | 0.29 |
| 6 | 1153 | 1122 - 1174 | 192 | 0.22 |

![Rate](../figures/rate/nano_esp32_offline.png)

## What it does not cover

- It only checks the board responses. It does not check that the LED, servo, strip or display react.
- It does not validate the accuracy of analog readings or that a written value is the one read back.
- It measures from Python. The latency from LabVIEW is not measured.
- One board, one cable and one computer.
