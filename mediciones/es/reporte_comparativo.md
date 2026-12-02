# Comparativa de placas, firmware LV_ESP32 3.0.0

Mediciones del 24 y 25 de noviembre de 2026 con `tools/medir.py`, desde Python en Windows 11, a 115200 baudios. Cada placa: 3 corridas, 1000 comandos por tipo para la latencia, 10 s por prueba de tasa y 10 000 comandos por corrida para los fallos. El detalle de cada placa está en su reporte individual.

## Resumen

- Las cinco configuraciones pasan todas las verificaciones del protocolo salvo una limitación conocida cada una (ver Hallazgos).
- Ningún fallo de comunicación en 150 000 comandos (30 000 por placa).
- La Nano ESP32 es la más rápida: 0.78 ms por lectura analógica y unas 1170 lecturas/s. El Uno es el más lento: 4.07 ms y unas 240 lecturas/s.
- La velocidad la marca sobre todo el chip USB de la placa, no el microcontrolador: el Nano y el Uno tienen el mismo microcontrolador y el Nano responde el doble de rápido; el Nano y la Wrover usan el mismo chip USB y tienen casi la misma latencia.

## Tabla general

| Placa | Variante | Chip USB | Protocolo | Lectura analógica, mediana (ms) | p99 (ms) | Lecturas/s, 1 canal | Fallos |
|---|---|---|---|---|---|---|---|
| Nano ESP32 | base | USB nativo | 66 / 67 | 0.78 | 2.67 | 1169 | 0 / 30 000 |
| ESP32 Wrover | base | CH340 | 75 / 76 | 2.62 | 3.19 | 370 | 0 / 30 000 |
| ESP32 Wrover | ONLINE | CH340 | 68 / 69 | 2.69 | 4.89 | 344 | 0 / 30 000 |
| Arduino Nano | base | CH340 | 61 / 62 | 2.71 | 6.14 | 313 | 0 / 30 000 |
| Arduino Uno R3 | base | ATmega16U2 | 59 / 60 | 4.07 | 7.45 | 239 | 0 / 30 000 |

Con cero fallos en 30 000 comandos, la cota superior de la tasa de fallo al 95 % es 1 × 10⁻⁴ por placa.

## Latencia

Mediana de ida y vuelta en ms (p99 entre paréntesis).

| Placa | Ping | Escribir salida digital | Leer entrada analógica |
|---|---|---|---|
| Nano ESP32 | 0.28 (0.88) | 0.34 (1.22) | 0.78 (2.67) |
| ESP32 Wrover | 1.91 (3.39) | 2.18 (2.70) | 2.62 (3.19) |
| ESP32 Wrover ONLINE | 1.89 (4.34) | 2.27 (4.69) | 2.69 (4.89) |
| Arduino Nano | 1.83 (5.65) | 2.03 (5.59) | 2.71 (6.14) |
| Arduino Uno R3 | 4.02 (6.54) | 4.03 (6.66) | 4.07 (7.45) |

![Latencia por placa](../figures/comparison/latency.png)

## Tasa de lectura

Lecturas analógicas por segundo en total, leyendo canales en secuencia. La tasa total casi no cambia con el número de canales: se reparte entre ellos.

| Placa | 1 canal | 2 canales | 4 canales | 6 canales |
|---|---|---|---|---|
| Nano ESP32 | 1169 | 1178 | 1148 | 1153 |
| ESP32 Wrover | 370 | 366 | 342 | 346 |
| ESP32 Wrover ONLINE | 344 | 344 | 317 | 321 |
| Arduino Nano | 313 | 317 | 316 | 326 |
| Arduino Uno R3 | 239 | 238 | 238 | - |

![Tasa por placa](../figures/comparison/rate.png)

## Hallazgos

1. **`C1` en la variante base (todas las placas base).** Responde `XX`, pero los bytes de sus parámetros se leen como comandos nuevos. Antes de mandar comandos de WiFi o FTP hay que confirmar la variante con `EF`.
2. **`C4` en la variante ONLINE.** Si el WiFi nunca se conectó, la placa envía una línea de error del sistema antes del `AA`. Documentado en la wiki como limitación conocida.
3. **Primera escritura al LCD.** Tarda unos 1.08 s después de que la placa arranca, por un `delay(1000)` dentro de la librería `LiquidCrystal_I2C`. Con un timeout de 1 s falla esa primera vez. En el Uno y el Nano pasa cada vez que se abre el puerto, porque se reinician al abrirlo.
4. **ONLINE frente a base en la Wrover.** Con el WiFi apagado la mediana es igual, pero el p99 sube de 3.19 a 4.89 ms y la tasa baja un 7 %.

## Lo que no cubre

- La Nucleo F303K8 no está medida.
- La variante ONLINE se midió con el WiFi apagado; con WiFi conectado o FTP activo no está medida.
- Solo se miran las respuestas de la placa, no el efecto físico ni la exactitud de las lecturas.
- Se mide desde Python; desde LabVIEW no está medido. Una sola computadora.
- La explicación del chip USB sale de comparar placas; para separar el tiempo del firmware hace falta el analizador lógico.

## Reportes por placa

[Nano ESP32](reporte_nano_esp32_offline.md) · [Wrover](reporte_wrover_offline.md) · [Wrover ONLINE](reporte_wrover_online.md) · [Nano](reporte_nano_offline.md) · [Uno](reporte_uno_offline.md)
