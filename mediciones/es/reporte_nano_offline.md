# Reporte de pruebas del firmware

Placa: `LV,AVR,3.0.0,-,NANO,7,2,6,0,3,2,2`. Puerto COM6 a 115200 baudios. Windows-10-10.0.26200-SP0. Fecha: 2026-11-25.

## Resumen

- Protocolo: 61 de 62 verificaciones correctas.
- Latencia de una lectura analogica: mediana 2.71 ms, p99 6.14 ms.
- Tasa de lectura: 313 lecturas/s con un canal y 326/s en total con 6 canales.
- Fallos: 0 en 30000 comandos (cota superior al 95 %: 1.0e-04).

## Protocolo

| Grupo | Correctas | Total |
|---|---|---|
| Identidad | 2 | 2 |
| Salidas digitales | 5 | 5 |
| Entradas digitales | 8 | 8 |
| Entradas analogicas | 7 | 7 |
| Salida analogica (DAC) | 4 | 4 |
| PWM | 10 | 10 |
| Servo | 8 | 8 |
| NeoPixel | 9 | 9 |
| LCD | 1 | 1 |
| Generador de funciones | 1 | 1 |
| WiFi y FTP | 3 | 4 |
| Robustez | 3 | 3 |

No pasaron:

| Prueba | Enviado | Recibido |
|---|---|---|
| WiFi y FTP: C1 en variante base debe dar solo XX, pero sus parametros se leen como comandos | `c1 03 08 ...` | `XXAAXXXXXXXXXX` |

## Velocidad

3 corridas; en cada una se vuelve a abrir el puerto. Latencia con 1000 comandos por tipo.

| Comando | Mediana (ms) | Mediana por corrida (ms) | p99 (ms) | Maximo (ms) | Fallos |
|---|---|---|---|---|---|
| Ping | 1.83 | 1.83 - 1.83 | 5.65 | 7.0 | 0 |
| Escribir salida digital | 2.03 | 2.02 - 2.04 | 5.59 | 8.9 | 0 |
| Leer entrada analogica | 2.71 | 2.68 - 2.76 | 6.14 | 8.6 | 0 |

![Latency](../figures/latency/nano_offline.png)

| Canales | Lecturas/s en total | Rango entre corridas | Por canal | Variacion entre lecturas (ms) |
|---|---|---|---|---|
| 1 | 313 | 311 - 315 | 313 | 0.99 |
| 2 | 317 | 316 - 319 | 159 | 0.94 |
| 4 | 316 | 311 - 320 | 79 | 0.99 |
| 6 | 326 | 316 - 343 | 54 | 0.90 |

![Rate](../figures/rate/nano_offline.png)

## Que no cubre

- Solo mira las respuestas de la placa. No comprueba que el LED, el servo, la tira o la pantalla reaccionen.
- No valida la exactitud de las lecturas analogicas ni que un valor escrito sea el que se lee.
- Mide desde Python. La latencia desde LabVIEW no esta medida.
- Una placa, un cable y una computadora.
