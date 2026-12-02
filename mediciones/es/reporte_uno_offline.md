# Reporte de pruebas del firmware

Placa: `LV,AVR,3.0.0,-,UNO,7,2,4,0,3,2,2`. Puerto COM5 a 115200 baudios. Windows-10-10.0.26200-SP0. Fecha: 2026-11-25.

## Resumen

- Protocolo: 59 de 60 verificaciones correctas.
- Latencia de una lectura analogica: mediana 4.07 ms, p99 7.45 ms.
- Tasa de lectura: 239 lecturas/s con un canal y 238/s en total con 4 canales.
- Fallos: 0 en 30000 comandos (cota superior al 95 %: 1.0e-04).

## Protocolo

| Grupo | Correctas | Total |
|---|---|---|
| Identidad | 2 | 2 |
| Salidas digitales | 5 | 5 |
| Entradas digitales | 8 | 8 |
| Entradas analogicas | 5 | 5 |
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
| Ping | 4.02 | 4.01 - 4.03 | 6.54 | 8.7 | 0 |
| Escribir salida digital | 4.03 | 4.03 - 4.04 | 6.66 | 10.1 | 0 |
| Leer entrada analogica | 4.07 | 4.06 - 4.10 | 7.45 | 9.0 | 0 |

![Latency](../figures/latency/uno_offline.png)

| Canales | Lecturas/s en total | Rango entre corridas | Por canal | Variacion entre lecturas (ms) |
|---|---|---|---|---|
| 1 | 239 | 233 - 243 | 239 | 0.77 |
| 2 | 238 | 229 - 244 | 119 | 0.81 |
| 4 | 238 | 231 - 242 | 59 | 0.89 |

![Rate](../figures/rate/uno_offline.png)

## Que no cubre

- Solo mira las respuestas de la placa. No comprueba que el LED, el servo, la tira o la pantalla reaccionen.
- No valida la exactitud de las lecturas analogicas ni que un valor escrito sea el que se lee.
- Mide desde Python. La latencia desde LabVIEW no esta medida.
- Una placa, un cable y una computadora.
