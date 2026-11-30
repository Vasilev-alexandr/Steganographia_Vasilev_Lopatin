import argparse
from collections import Counter
from pathlib import Path

from main import FILES, read_trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "trace_dir",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="папка с трассами (по умолчанию папка скрипта)",
    )
    args = parser.parse_args()

    for filename in FILES:
        path = args.trace_dir / filename
        try:
            counts = Counter(read_trace(path))
        except OSError as error:
            parser.error(str(error))

        total = sum(counts.values())
        if total == 0:
            parser.error(f"В файле {path} не найдено команд для анализа.")

        print(f"\n### {filename}")
        print("| Команда | Количество | Доля, % |")
        print("|---|---:|---:|")
        for command, count in sorted(counts.items(), key=lambda row: (-row[1], row[0])):
            percent = f"{100 * count / total:.4f}".replace(".", ",")
            print(f"| `{command}` | {count} | {percent} |")
        print(f"| **Всего** | {total} | 100,0000 |")


if __name__ == "__main__":
    main()
