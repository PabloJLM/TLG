# Reporte de pruebas del firmware

Placa: `LV,ESP32,3.0.0,-,ESP32-U,10,3,6,1,2,2,2`. Puerto COM6 a 115200 baudios. Windows-10-10.0.26200-SP0. Fecha: 2026-11-24.

## Resumen

- Protocolo: 75 de 76 verificaciones correctas.
- Latencia de una lectura analogica: mediana 2.62 ms, p99 3.19 ms.
- Tasa de lectura: 370 lecturas/s con un canal y 346/s en total con 6 canales.
- Fallos: 0 en 30000 comandos (cota superior al 95 %: 1.0e-04).

## Protocolo

| Grupo | Correctas | Total |
|---|---|---|
| Identidad | 2 | 2 |
| Salidas digitales | 7 | 7 |
| Entradas digitales | 11 | 11 |
| Entradas analogicas | 7 | 7 |
| Salida analogica (DAC) | 4 | 4 |
| PWM | 7 | 7 |
| Servo | 8 | 8 |
| NeoPixel | 9 | 9 |
| LCD | 1 | 1 |
| Generador de funciones | 13 | 13 |
| WiFi y FTP | 3 | 4 |
| Robustez | 3 | 3 |

No pasaron:

| Prueba | Enviado | Recibido |
|---|---|---|
| WiFi y FTP: C1 en variante base debe dar solo XX, pero sus parametros se leen como comandos | `c1 03 08 ...` | `XXAAXXXXXXXXXXXXXXXXXX` |

## Velocidad

3 corridas; en cada una se vuelve a abrir el puerto. Latencia con 1000 comandos por tipo.

| Comando | Mediana (ms) | Mediana por corrida (ms) | p99 (ms) | Maximo (ms) | Fallos |
|---|---|---|---|---|---|
| Ping | 1.91 | 1.88 - 1.97 | 3.39 | 4.5 | 0 |
| Escribir salida digital | 2.18 | 2.17 - 2.18 | 2.70 | 4.7 | 0 |
| Leer entrada analogica | 2.62 | 2.55 - 2.75 | 3.19 | 5.9 | 0 |

![Latency](../figures/latency/wrover_offline.png)

| Canales | Lecturas/s en total | Rango entre corridas | Por canal | Variacion entre lecturas (ms) |
|---|---|---|---|---|
| 1 | 370 | 364 - 375 | 370 | 0.27 |
| 2 | 366 | 362 - 369 | 183 | 0.25 |
| 4 | 342 | 339 - 344 | 85 | 0.30 |
| 6 | 346 | 345 - 346 | 58 | 0.26 |

![Rate](../figures/rate/wrover_offline.png)

## Que no cubre

- Solo mira las respuestas de la placa. No comprueba que el LED, el servo, la tira o la pantalla reaccionen.
- No valida la exactitud de las lecturas analogicas ni que un valor escrito sea el que se lee.
- Mide desde Python. La latencia desde LabVIEW no esta medida.
- Una placa, un cable y una computadora.
