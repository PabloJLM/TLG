import argparse
import os
import platform
import random
import statistics
import sys
import time

import matplotlib
import serial
import serial.tools.list_ports

matplotlib.use("Agg")
import matplotlib.pyplot as plt

NOW = time.perf_counter_ns
ACK = b"AA"
NACK = b"XX"

G_ID = ("Identidad", "Identity")
G_DO = ("Salidas digitales", "Digital outputs")
G_DI = ("Entradas digitales", "Digital inputs")
G_AI = ("Entradas analogicas", "Analog inputs")
G_DAC = ("Salida analogica (DAC)", "Analog output (DAC)")
G_PWM = ("PWM", "PWM")
G_SERVO = ("Servo", "Servo")
G_NEO = ("NeoPixel", "NeoPixel")
G_LCD = ("LCD", "LCD")
G_GEN = ("Generador de funciones", "Function generator")
G_NET = ("WiFi y FTP", "WiFi and FTP")
G_ROB = ("Robustez", "Robustness")

LAT_NAMES = {
    "ping": ("Ping", "Ping"),
    "do": ("Escribir salida digital", "Digital output write"),
    "ai": ("Leer entrada analogica", "Analog input read"),
}


def n(es, en, *args):
    return (es % args, en % args)


class Link:
    def __init__(self, port):
        self.s = serial.Serial(port, 115200, timeout=0.05, write_timeout=2)
        time.sleep(2)
        self.s.reset_input_buffer()

    def ask(self, frame, line=False, timeout=1.0):
        self.s.reset_input_buffer()
        buf = bytearray()
        t0 = NOW()
        self.s.write(frame)
        limit = t0 + int(timeout * 1e9)
        while NOW() < limit:
            c = self.s.read(1 if line else 2 - len(buf))
            if c:
                buf += c
                if line and c == b"\n":
                    break
                if not line and len(buf) >= 2:
                    break
        return (NOW() - t0) / 1e6, bytes(buf)

    def close(self):
        self.s.close()


def find_board():
    for p in serial.tools.list_ports.comports():
        if "bluetooth" in (p.description or "").lower():
            continue
        try:
            link = Link(p.device)
            _, rx = link.ask(bytes([0xF0]))
            link.close()
        except Exception:
            continue
        if rx == ACK:
            return p.device
    return None


def pct(values, p):
    v = sorted(values)
    k = (len(v) - 1) * p / 100
    f = int(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def valid_ai(rx):
    try:
        return 0 <= int(rx.decode().strip()) <= 4095
    except ValueError:
        return False


def fields(rx):
    return rx.decode(errors="ignore").strip().split(",")


CHECKS = {
    "ack": lambda rx: rx == ACK,
    "nack": lambda rx: rx == NACK,
    "dig": lambda rx: rx in (b"A0", b"A1"),
    "ai": valid_ai,
    "invalid_channel": lambda rx: rx.decode(errors="ignore").strip() == "-2",
    "id": lambda rx: len(fields(rx)) == 12 and fields(rx)[0] == "LV",
    "gen_on": lambda rx: len(fields(rx)) == 5 and fields(rx)[0] == "1",
    "gen_off": lambda rx: len(fields(rx)) == 5 and fields(rx)[0] == "0",
    "net_state": lambda rx: len(fields(rx)) == 5 and fields(rx)[0] in ("0", "1", "2", "3"),
}


def verify(link):
    rows = []

    def test(group, name, frame, kind, line=False, timeout=1.0):
        _, rx = link.ask(frame, line, timeout)
        if not rx:
            time.sleep(1.0)
        time.sleep(0.03)
        extra = link.s.read(64)
        ok = CHECKS[kind](rx) and not extra
        shown = rx.decode("ascii", "replace").strip() or "-"
        rows.append((group, name, frame.hex(" "), shown + (" (+extra)" if extra else ""), ok))
        return rx

    rx = test(G_ID, ("Ping", "Ping"), bytes([0xF0]), "ack")
    rx = test(G_ID, ("Identidad (EF)", "Identity (EF)"), bytes([0xEF]), "id", line=True)
    f = fields(rx)
    cnt = dict(zip(("di", "do", "ai", "ao", "pwm", "servo", "neo"), [int(x) for x in f[5:12]]))
    online = "ONLINE" in f[1]
    wrover = f[4].startswith("ESP32") and cnt["ao"] > 0

    for ch in range(cnt["do"]):
        for v in (1, 0):
            test(G_DO, n("canal %d = %d", "channel %d = %d", ch, v), bytes([1, ch, v]), "ack")
    test(G_DO, n("canal %d (no existe)", "channel %d (does not exist)", cnt["do"]), bytes([1, cnt["do"], 1]), "nack")
    for ch in range(cnt["di"]):
        test(G_DI, n("canal %d", "channel %d", ch), bytes([2, ch, 0]), "dig")
    test(G_DI, n("canal %d (no existe)", "channel %d (does not exist)", cnt["di"]), bytes([2, cnt["di"], 0]), "nack")
    for ch in range(cnt["ai"]):
        test(G_AI, n("canal %d", "channel %d", ch), bytes([5, ch]), "ai", line=True)
    test(G_AI, n("canal %d (no existe)", "channel %d (does not exist)", cnt["ai"]), bytes([5, cnt["ai"]]), "invalid_channel", line=True)
    for v in (0, 128, 255):
        test(G_DAC, n("canal 0 = %d", "channel 0 = %d", v), bytes([6, 0, v]), "ack" if cnt["ao"] else "nack")
    ch = max(cnt["ao"], 1)
    test(G_DAC, n("canal %d (no existe)", "channel %d (does not exist)", ch), bytes([6, ch, 0]), "nack")
    for ch in range(cnt["pwm"]):
        for v in (0, 128, 255):
            test(G_PWM, n("canal %d = %d", "channel %d = %d", ch, v), bytes([7, ch, v]), "ack")
    test(G_PWM, n("canal %d (no existe)", "channel %d (does not exist)", cnt["pwm"]), bytes([7, cnt["pwm"], 0]), "nack")
    for ch in range(cnt["servo"]):
        for a in (0, 90, 180):
            test(G_SERVO, n("canal %d a %d grados", "channel %d to %d degrees", ch, a), bytes([8, ch, a]), "ack")
    test(G_SERVO, ("200 grados (se recorta a 180)", "200 degrees (clipped to 180)"), bytes([8, 0, 200]), "ack")
    test(G_SERVO, n("canal %d (no existe)", "channel %d (does not exist)", cnt["servo"]), bytes([8, cnt["servo"], 90]), "nack")

    test(G_NEO, ("toda la tira", "whole strip"), bytes([3, 255, 0, 0]), "ack")
    test(G_NEO, ("pixel 0", "pixel 0"), bytes([4, 0, 0, 255, 0]), "ack")
    test(G_NEO, ("pixel 15", "pixel 15"), bytes([4, 15, 0, 0, 255]), "ack")
    test(G_NEO, ("pixel 16 (no existe)", "pixel 16 (does not exist)"), bytes([4, 16, 0, 0, 255]), "nack")
    for op in range(cnt["neo"]):
        test(G_NEO, n("pin opcion %d", "pin option %d", op), bytes([0x0A, op]), "ack")
    test(G_NEO, n("pin opcion %d (no existe)", "pin option %d (does not exist)", cnt["neo"]), bytes([0x0A, cnt["neo"]]), "nack")
    test(G_NEO, ("pin opcion 0", "pin option 0"), bytes([0x0A, 0]), "ack")
    test(G_NEO, ("apagar", "turn off"), bytes([3, 0, 0, 0]), "ack")

    text = b"Test"
    test(G_LCD, ("escribir texto", "write text"), bytes([9, 0x27, 0, 0, len(text)]) + text, "ack", timeout=3.0)

    def gen(freq_mhz, shape=0, ch=0):
        return bytes([0xD0, ch, shape]) + freq_mhz.to_bytes(4, "big") + bytes([200, 128, 50])

    if wrover:
        test(G_GEN, ("seno 1 Hz", "sine 1 Hz"), gen(1000), "ack")
        test(G_GEN, ("estado activo", "state while running"), bytes([0xD2, 0]), "gen_on", line=True)
        for shape in (1, 2, 3):
            test(G_GEN, n("forma %d a 10 Hz", "shape %d at 10 Hz", shape), gen(10000, shape), "ack")
        test(G_GEN, ("2 kHz (maximo)", "2 kHz (maximum)"), gen(2000000), "ack")
        test(G_GEN, ("2.001 kHz (sobre el maximo)", "2.001 kHz (above the maximum)"), gen(2001000), "nack")
        test(G_GEN, ("frecuencia 0", "frequency 0"), gen(0), "nack")
        test(G_GEN, ("forma invalida", "invalid shape"), gen(1000, 9), "nack")
        test(G_GEN, ("canal 1 (sin DAC)", "channel 1 (no DAC)"), gen(1000, 0, 1), "nack")
        test(G_GEN, ("parar", "stop"), bytes([0xD1, 0]), "ack")
        test(G_GEN, ("estado parado", "state while stopped"), bytes([0xD2, 0]), "gen_off", line=True)
        test(G_GEN, ("estado canal 1", "state of channel 1"), bytes([0xD2, 1]), "invalid_channel", line=True)
    else:
        test(G_GEN, ("iniciar (la placa no lo tiene)", "start (the board does not have it)"), gen(1000), "nack")

    if not online:
        for c in (0xC2, 0xC3, 0xC4):
            test(G_NET, n("comando 0x%02X en variante base", "command 0x%02X on the base variant", c), bytes([c]), "nack")
        link.s.reset_input_buffer()
        link.s.write(bytes([0xC1, 3, 8]) + b"lab12345678")
        time.sleep(0.8)
        rx = link.s.read(64)
        rows.append((G_NET,
                     ("C1 en variante base debe dar solo XX, pero sus parametros se leen como comandos",
                      "C1 on the base variant should answer only XX, but its parameters are read as commands"),
                     "c1 03 08 ...", rx.decode("ascii", "replace"), rx == NACK))
        time.sleep(0.5)
        link.s.reset_input_buffer()
    else:
        test(G_NET, ("estado (C3)", "state (C3)"), bytes([0xC3]), "net_state", line=True)
        test(G_NET, ("FTP apagado (C6 00)", "FTP off (C6 00)"), bytes([0xC6, 0]), "ack")
        test(G_NET, ("desconectar sin WiFi conectado (C4)", "disconnect while WiFi is not connected (C4)"), bytes([0xC4]), "ack")
        time.sleep(0.5)
        link.s.reset_input_buffer()

    test(G_ROB, ("comando inexistente 0x77", "unknown command 0x77"), bytes([0x77]), "nack")
    link.s.reset_input_buffer()
    link.s.write(bytes([1, 0]))
    time.sleep(0.6)
    rx = link.s.read(8)
    rows.append((G_ROB, ("trama incompleta: responde XX por timeout", "incomplete frame: answers XX after the timeout"),
                 "01 00", rx.decode("ascii", "replace") or "-", rx == NACK))
    test(G_ROB, ("ping despues de la trama incompleta", "ping after the incomplete frame"), bytes([0xF0]), "ack")

    for fr in (bytes([1, 0, 0]), bytes([1, 1, 0]), bytes([1, 2, 0]), bytes([6, 0, 0]),
               bytes([7, 0, 0]), bytes([7, 1, 0]), bytes([3, 0, 0, 0]), bytes([0xD1, 0])):
        link.ask(fr)
    return f, cnt, rows


def latency(link, count):
    out = {}
    for key, frame, line in (("ping", bytes([0xF0]), False),
                             ("do", bytes([1, 0, 1]), False),
                             ("ai", bytes([5, 0]), True)):
        for _ in range(50):
            link.ask(frame, line)
        samples, fails = [], 0
        for _ in range(count):
            ms, rx = link.ask(frame, line)
            if valid_ai(rx) if line else rx == ACK:
                samples.append(ms)
            else:
                fails += 1
        out[key] = (samples, fails)
    link.ask(bytes([1, 0, 0]))
    return out


def rate(link, channels, seconds):
    frames = [bytes([5, c]) for c in range(channels)]
    gaps, last, ok, fails = [], None, 0, 0
    t0 = NOW()
    while NOW() - t0 < seconds * 1e9:
        for fr in frames:
            _, rx = link.ask(fr, True)
            if valid_ai(rx):
                t = NOW()
                if last:
                    gaps.append((t - last) / 1e6)
                last = t
                ok += 1
            else:
                fails += 1
    elapsed = (NOW() - t0) / 1e9
    return ok / elapsed, statistics.pstdev(gaps), fails


def failures(link, count):
    mix = [(bytes([0xF0]), False), (bytes([1, 0, 1]), False), (bytes([1, 0, 0]), False), (bytes([5, 0]), True)]
    bad = 0
    for _ in range(count):
        frame, line = random.choice(mix)
        _, rx = link.ask(frame, line)
        if not (valid_ai(rx) if line else rx == ACK):
            bad += 1
            time.sleep(0.2)
    link.ask(bytes([1, 0, 0]))
    return bad


def channel_list(total):
    return sorted({c for c in (1, 2, 4, total) if c <= total})


def plot_latency(path, samples):
    fig, axes = plt.subplots(1, len(samples), figsize=(12, 3.4))
    for ax, (key, values) in zip(axes, samples.items()):
        top = pct(values, 99.9) * 1.05
        ax.hist([v for v in values if v <= top], bins=50, color="#2b6cb0")
        ax.axvline(pct(values, 50), color="black", linestyle="--", linewidth=1)
        ax.set_title(LAT_NAMES[key][1])
        ax.set_xlabel("latency (ms)")
    axes[0].set_ylabel("count")
    fig.suptitle("Round-trip latency (dashed line = median, axis up to p99.9)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_rate(path, rates):
    chs = list(rates)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
    for run in range(len(rates[chs[0]])):
        a1.plot(chs, [rates[c][run][0] for c in chs], "o-", alpha=0.5, label="run %d" % (run + 1))
        a2.plot(chs, [rates[c][run][0] / c for c in chs], "o-", alpha=0.5)
    a1.set_ylabel("readings per second (total)")
    a2.set_ylabel("readings per second (per channel)")
    a1.legend()
    for ax in (a1, a2):
        ax.set_xlabel("channels read in sequence")
        ax.set_xticks(chs)
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def build(i, data):
    def x(es, en):
        return en if i else es

    ident, port, checks, lat, rates, bad_total, total, runs, count, img = data
    all_lat = {k: sum((s for s, _ in v), []) for k, v in lat.items()}
    ai = all_lat["ai"]
    r_first = [r[0] for r in rates[min(rates)]]
    r_last = [r[0] for r in rates[max(rates)]]
    passed = sum(1 for r in checks if r[4])
    L = [x("# Reporte de pruebas del firmware\n", "# Firmware test report\n")]
    L.append(x("Placa: `%s`. Puerto %s a 115200 baudios. %s. Fecha: %s.\n",
               "Board: `%s`. Port %s at 115200 baud. %s. Date: %s.\n") % (
        ",".join(ident), port, platform.platform(), time.strftime("%Y-%m-%d")))

    L.append(x("## Resumen\n", "## Summary\n"))
    L.append(x("- Protocolo: %d de %d verificaciones correctas.", "- Protocol: %d of %d checks passed.") % (passed, len(checks)))
    L.append(x("- Latencia de una lectura analogica: mediana %.2f ms, p99 %.2f ms.",
               "- Analog read latency: median %.2f ms, p99 %.2f ms.") % (pct(ai, 50), pct(ai, 99)))
    L.append(x("- Tasa de lectura: %.0f lecturas/s con un canal y %.0f/s en total con %d canales.",
               "- Read rate: %.0f readings/s with one channel and %.0f/s in total with %d channels.") % (
        statistics.fmean(r_first), statistics.fmean(r_last), max(rates)))
    L.append(x("- Fallos: %d en %d comandos (cota superior al 95 %%: %.1e).\n",
               "- Failures: %d in %d commands (95 %% upper bound: %.1e).\n") % (
        bad_total, total, 3 / total if bad_total == 0 else bad_total / total))

    L.append(x("## Protocolo\n", "## Protocol\n"))
    groups = {}
    for g, _, _, _, ok in checks:
        groups.setdefault(g, [0, 0])
        groups[g][0] += ok
        groups[g][1] += 1
    L.append(table((x("Grupo", "Group"), x("Correctas", "Passed"), "Total"), [(g[i], v[0], v[1]) for g, v in groups.items()]))
    bad = [r for r in checks if not r[4]]
    if bad:
        L.append(x("\nNo pasaron:\n", "\nFailed:\n"))
        L.append(table((x("Prueba", "Test"), x("Enviado", "Sent"), x("Recibido", "Received")),
                       [("%s: %s" % (r[0][i], r[1][i]), "`%s`" % r[2], "`%s`" % r[3]) for r in bad]))
    L.append("")

    L.append(x("## Velocidad\n", "## Speed\n"))
    L.append(x("%d corridas; en cada una se vuelve a abrir el puerto. Latencia con %d comandos por tipo.\n",
               "%d runs; the port is reopened in each one. Latency with %d commands per type.\n") % (runs, count))
    rows = []
    for key, vals in lat.items():
        meds = [statistics.median(s) for s, _ in vals]
        pooled = all_lat[key]
        rows.append((LAT_NAMES[key][i], "%.2f" % pct(pooled, 50), "%.2f - %.2f" % (min(meds), max(meds)),
                     "%.2f" % pct(pooled, 99), "%.1f" % max(pooled), sum(f for _, f in vals)))
    L.append(table((x("Comando", "Command"), x("Mediana (ms)", "Median (ms)"), x("Mediana por corrida (ms)", "Median per run (ms)"),
                    "p99 (ms)", x("Maximo (ms)", "Maximum (ms)"), x("Fallos", "Failures")), rows))
    L.append("\n![Latency](../figures/latency/%s.png)\n" % img)
    rows = []
    for ch, vals in rates.items():
        per = [v[0] for v in vals]
        rows.append((ch, "%.0f" % statistics.fmean(per), "%.0f - %.0f" % (min(per), max(per)),
                     "%.0f" % (statistics.fmean(per) / ch), "%.2f" % statistics.fmean(v[1] for v in vals)))
    L.append(table((x("Canales", "Channels"), x("Lecturas/s en total", "Readings/s in total"), x("Rango entre corridas", "Range across runs"),
                    x("Por canal", "Per channel"), x("Variacion entre lecturas (ms)", "Spread between readings (ms)")), rows))
    L.append("\n![Rate](../figures/rate/%s.png)\n" % img)

    L.append(x("## Que no cubre\n", "## What it does not cover\n"))
    L.append(x("- Solo mira las respuestas de la placa. No comprueba que el LED, el servo, la tira o la pantalla reaccionen.",
               "- It only checks the board responses. It does not check that the LED, servo, strip or display react."))
    L.append(x("- No valida la exactitud de las lecturas analogicas ni que un valor escrito sea el que se lee.",
               "- It does not validate the accuracy of analog readings or that a written value is the one read back."))
    L.append(x("- Mide desde Python. La latencia desde LabVIEW no esta medida.",
               "- It measures from Python. The latency from LabVIEW is not measured."))
    L.append(x("- Una placa, un cable y una computadora.", "- One board, one cable and one computer."))
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port")
    ap.add_argument("--name", default="wrover_offline")
    ap.add_argument("--out", default="mediciones")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--count", type=int, default=1000)
    ap.add_argument("--seconds", type=float, default=10)
    ap.add_argument("--failure-count", type=int, default=10000)
    a = ap.parse_args()

    port = a.port or find_board()
    if not port:
        sys.exit("Board not found. Use --port COMx.")
    for d in ("es", "en", os.path.join("figures", "latency"), os.path.join("figures", "rate")):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)

    lat, rates, bad_total, total = {}, {}, 0, 0
    ident, cnt, checks = None, None, None
    for run in range(1, a.runs + 1):
        print("Run %d of %d" % (run, a.runs))
        link = Link(port)
        if run == 1:
            ident, cnt, checks = verify(link)
        for key, res in latency(link, a.count).items():
            lat.setdefault(key, []).append(res)
        for ch in channel_list(cnt["ai"]):
            rates.setdefault(ch, []).append(rate(link, ch, a.seconds))
        bad_total += failures(link, a.failure_count)
        total += a.failure_count
        link.close()

    img = a.name
    plot_latency(os.path.join(a.out, "figures", "latency", img + ".png"), {k: sum((s for s, _ in v), []) for k, v in lat.items()})
    plot_rate(os.path.join(a.out, "figures", "rate", img + ".png"), rates)
    data = (ident, port, checks, lat, rates, bad_total, total, a.runs, a.count, img)
    for i, lang, prefix in ((0, "es", "reporte_"), (1, "en", "report_")):
        path = os.path.join(a.out, lang, prefix + a.name + ".md")
        with open(path, "w", encoding="utf8", newline="\n") as fh:
            fh.write(build(i, data))
        print("Done: " + path)


if __name__ == "__main__":
    main()
