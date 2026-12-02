# Reporte de pruebas del firmware

Placa: `LV,ESP32,3.0.0,-,NANO-ESP32,10,3,6,0,3,2,2`. Puerto COM16 a 115200 baudios. Windows-10-10.0.26200-SP0. Fecha: 2026-11-24.

## Resumen

- Protocolo: 66 de 67 verificaciones correctas.
- Latencia de una lectura analogica: mediana 0.78 ms, p99 2.67 ms.
- Tasa de lectura: 1169 lecturas/s con un canal y 1153/s en total con 6 canales.
- Fallos: 0 en 30000 comandos (cota superior al 95 %: 1.0e-04).

## Protocolo

| Grupo | Correctas | Total |
|---|---|---|
| Identidad | 2 | 2 |
| Salidas digitales | 7 | 7 |
| Entradas digitales | 11 | 11 |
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
| WiFi y FTP: C1 en variante base debe dar solo XX, pero sus parametros se leen como comandos | `c1 03 08 ...` | `XXAAXXXXXXXXXXXXXXXXXX` |

## Velocidad

3 corridas; en cada una se vuelve a abrir el puerto. Latencia con 1000 comandos por tipo.

| Comando | Mediana (ms) | Mediana por corrida (ms) | p99 (ms) | Maximo (ms) | Fallos |
|---|---|---|---|---|---|
| Ping | 0.28 | 0.26 - 0.30 | 0.88 | 4.1 | 0 |
| Escribir salida digital | 0.34 | 0.33 - 0.35 | 1.22 | 3.6 | 0 |
| Leer entrada analogica | 0.78 | 0.77 - 0.78 | 2.67 | 5.2 | 0 |

![Latency](../figures/latency/nano_esp32_offline.png)

| Canales | Lecturas/s en total | Rango entre corridas | Por canal | Variacion entre lecturas (ms) |
|---|---|---|---|---|
| 1 | 1169 | 1143 - 1213 | 1169 | 0.32 |
| 2 | 1178 | 1167 - 1196 | 589 | 0.23 |
| 4 | 1148 | 1115 - 1182 | 287 | 0.29 |
| 6 | 1153 | 1122 - 1174 | 192 | 0.22 |

![Rate](../figures/rate/nano_esp32_offline.png)

## Que no cubre

- Solo mira las respuestas de la placa. No comprueba que el LED, el servo, la tira o la pantalla reaccionen.
- No valida la exactitud de las lecturas analogicas ni que un valor escrito sea el que se lee.
- Mide desde Python. La latencia desde LabVIEW no esta medida.
- Una placa, un cable y una computadora.
