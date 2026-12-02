# Reporte de pruebas del firmware

Placa: `LV,ESP32-ONLINE,3.0.0,80:F3:DA:57:A9:58,ESP32-U,8,1,6,1,2,2,2`. Puerto COM6 a 115200 baudios. Windows-10-10.0.26200-SP0. Fecha: 2026-11-25.

## Resumen

- Protocolo: 68 de 69 verificaciones correctas.
- Latencia de una lectura analogica: mediana 2.69 ms, p99 4.89 ms.
- Tasa de lectura: 344 lecturas/s con un canal y 321/s en total con 6 canales.
- Fallos: 0 en 30000 comandos (cota superior al 95 %: 1.0e-04).

## Protocolo

| Grupo | Correctas | Total |
|---|---|---|
| Identidad | 2 | 2 |
| Salidas digitales | 3 | 3 |
| Entradas digitales | 9 | 9 |
| Entradas analogicas | 7 | 7 |
| Salida analogica (DAC) | 4 | 4 |
| PWM | 7 | 7 |
| Servo | 8 | 8 |
| NeoPixel | 9 | 9 |
| LCD | 1 | 1 |
| Generador de funciones | 13 | 13 |
| WiFi y FTP | 2 | 3 |
| Robustez | 3 | 3 |

No pasaron:

| Prueba | Enviado | Recibido |
|---|---|---|
| WiFi y FTP: desconectar sin WiFi conectado (C4) | `c4` | `[ (+extra)` |

## Velocidad

3 corridas; en cada una se vuelve a abrir el puerto. Latencia con 1000 comandos por tipo.

| Comando | Mediana (ms) | Mediana por corrida (ms) | p99 (ms) | Maximo (ms) | Fallos |
|---|---|---|---|---|---|
| Ping | 1.89 | 1.88 - 1.93 | 4.34 | 7.3 | 0 |
| Escribir salida digital | 2.27 | 2.24 - 2.29 | 4.69 | 6.9 | 0 |
| Leer entrada analogica | 2.69 | 2.60 - 2.81 | 4.89 | 6.7 | 0 |

![Latency](../figures/latency/wrover_online.png)

| Canales | Lecturas/s en total | Rango entre corridas | Por canal | Variacion entre lecturas (ms) |
|---|---|---|---|---|
| 1 | 344 | 321 - 364 | 344 | 0.58 |
| 2 | 344 | 332 - 352 | 172 | 0.49 |
| 4 | 317 | 307 - 327 | 79 | 0.66 |
| 6 | 321 | 312 - 328 | 53 | 0.63 |

![Rate](../figures/rate/wrover_online.png)

## Que no cubre

- Solo mira las respuestas de la placa. No comprueba que el LED, el servo, la tira o la pantalla reaccionen.
- No valida la exactitud de las lecturas analogicas ni que un valor escrito sea el que se lee.
- Mide desde Python. La latencia desde LabVIEW no esta medida.
- Una placa, un cable y una computadora.
