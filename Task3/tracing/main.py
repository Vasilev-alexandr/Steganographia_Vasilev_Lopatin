import os
import random
import sys

import numpy as np

KEY = "cmp"
HARM = 20


FILES = ["bubble_sort_tracing.txt", "primes_tracing.txt", "check_key_tracing.txt"]

K_MAX = 10
TRIALS = 300
random.seed(2026)


# ---------- 0. Читаем трассу из экспорта IDA ----------
def read_trace(path):
    func = None
    trace = []
    with open(path, encoding="utf-8", errors="replace") as f:
        next(f)
        for line in f:
            cols = line.split("\t")
            if len(cols) < 3:
                continue
            address = cols[1].strip()
            instr = cols[2].strip()
            if address == "" or instr == "" or instr.startswith("Memory layout"):
                continue

            name = address.split(":")[1]
            name = name.split("+")[0]
            if func is None:
                func = name
            if name == func:
                trace.append(instr.split()[0])
    return trace


# ---------- 1. Сигнал F2 ----------
def make_signal(trace):
    signal = []
    for cmd in trace:
        if cmd == KEY:
            signal.append(1)
        else:
            signal.append(0)

    last = len(signal) - 1
    while last >= 0 and signal[last] == 0:
        last -= 1
    return signal[:last + 1]


# ---------- 2. ДПФ ----------
def dft(signal):
    return np.fft.fft(signal)


# ---------- 3. Мнимые части первых 20 гармоник ----------
def imag_parts(spectrum):
    return [spectrum[n].imag for n in range(1, HARM + 1)]


# ---------- 4. Compspec ----------
def zipf(i):
    total = sum(1 / k for k in range(1, HARM + 1))
    return (1 / i) / total


def compspec(im1, im2):
    result = 0
    for i in range(1, HARM):              # i = 1..19
        d1 = abs(im1[i - 1] - im1[i])     # |im1_i - im1_(i+1)|
        d2 = abs(im2[i - 1] - im2[i])     # |im2_i - im2_(i+1)|
        result += zipf(i) * abs(d1 - d2)
    return result


# ---------- Всё вместе: трасса -> водяной знак ----------
def watermark(trace):
    signal = make_signal(trace)
    spectrum = dft(signal)
    return imag_parts(spectrum)


# ---------- 5. Порча трассы (имитация изменения программы) ----------
def random_commands(trace, k):
    return [random.choice(trace) for _ in range(k)]


def add_start(trace, k):
    return random_commands(trace, k) + trace


def add_random(trace, k):
    pos = random.randint(0, len(trace))
    return trace[:pos] + random_commands(trace, k) + trace[pos:]


def add_end(trace, k):
    return trace + random_commands(trace, k)


def delete_random(trace, k):
    pos = random.randint(0, len(trace) - k)
    return trace[:pos] + trace[pos + k:]


SCENARIOS = [
    ("Добавление в начало", add_start),
    ("Добавление в случайное место", add_random),
    ("Добавление в конец", add_end),
    ("Удаление из случайного места", delete_random),
]


# ---------- 6. Эксперимент: таблица Compspec ----------
def experiment(name, trace):
    wm = watermark(trace)
    table = []
    for title, spoil in SCENARIOS:
        for k in range(1, K_MAX + 1):
            values = []
            for _ in range(TRIALS):
                changed = spoil(trace, k)
                values.append(compspec(wm, watermark(changed)))
            table.append((k, title, np.mean(values), np.var(values)))
        print(f"  {name}: {title} - готово")
    return table


def print_table(name, table):
    print(f"\nТаблица Compspec: {name} ({TRIALS} испытаний на каждое k)")
    for title, _ in SCENARIOS:
        print(f"\n  {title}")
        print(f"  {'k':>2}  {'среднее':>10}  {'дисперсия':>10}")
        for k, t, mean, var in table:
            if t == title:
                print(f"  {k:>2}  {mean:10.4f}  {var:10.4f}")


def analyze(path):
    trace = read_trace(path)
    signal = make_signal(trace)
    print("=" * 50)
    print("Файл:", os.path.basename(path))
    print("Команд в трассе:", len(trace))
    print("Длина сигнала:  ", len(signal), " единиц (cmp):", sum(signal))
    print("Начало сигнала: ", signal[:20])

    wm = watermark(trace)
    print("\nВодяной знак (мнимые части 20 гармоник):")
    for n, v in enumerate(wm, start=1):
        print(f"  гармоника {n:2}: {v:10.3f}")

    print("\nCompspec(эталон, эталон) =", compspec(wm, wm))
    changed = ["mov"] + trace

    print("\nВодяной знак после добавления команды в начало (мнимые части 20 гармоник):")
    for n, v in enumerate(watermark(changed), start=1):
        print(f"  гармоника {n:2}: {v:10.3f}")

    print("Compspec(эталон, +1 команда в начало) =", compspec(wm, watermark(changed)))


if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))
    for file in FILES:
        path = os.path.join(folder, file)
        analyze(path)
        name = file.replace("_tracing.txt", "")
        print(f"\nЭксперимент для {name} (может занять пару минут)...")
        table = experiment(name, read_trace(path))
        print_table(name, table)