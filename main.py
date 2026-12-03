"""Main program for SJF Non-Preemptive."""
import argparse
import sys

from core import make_processes, sjf_non_preemptive
from display import print_table, print_gantt, draw_gantt

SAMPLE = [(0, 7), (2, 4), (4, 1), (5, 4)]


def read_int(prompt, min_value):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Please enter an integer.")
            continue
        except (KeyboardInterrupt, EOFError):
            print("\nInput cancelled.")
            sys.exit(1)
        if value >= min_value:
            return value
        print(f"Value must be >= {min_value}. Please try again.")


def read_from_keyboard():
    n = read_int("Number of processes: ", 1)
    data = []
    for i in range(1, n + 1):
        at = read_int(f"P{i} - Arrival Time (AT >= 0): ", 0)
        bt = read_int(f"P{i} - Burst Time (BT >= 1): ", 1)
        data.append((at, bt))
    return data


def read_from_file(path):
    """Each non-empty, non-comment line must contain: AT BT."""
    data = []
    with open(path, encoding="utf-8") as file:
        for line_no, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) != 2:
                raise ValueError(
                    f"Line {line_no}: expected two values (AT BT), got '{line}'"
                )
            try:
                at, bt = int(parts[0]), int(parts[1])
            except ValueError:
                raise ValueError(f"Line {line_no}: AT and BT must be integers")
            if at < 0 or bt < 1:
                raise ValueError(f"Line {line_no}: require AT >= 0 and BT >= 1")
            data.append((at, bt))
    if not data:
        raise ValueError("Input file contains no processes")
    return data


def run(data, image=None):
    processes = make_processes(data)
    gantt = sjf_non_preemptive(processes)
    print_table(processes)
    print_gantt(gantt)
    if image and draw_gantt(gantt, image):
        print(f"\nGantt chart saved to: {image}")
    return processes, gantt


def main():
    parser = argparse.ArgumentParser(description="SJF Non-Preemptive")
    parser.add_argument("--sample", action="store_true",
                        help="use the sample P1-P4 data")
    parser.add_argument("--file", help="read input file (one AT BT pair per line)")
    parser.add_argument("--image", help="save Gantt chart image, e.g. gantt.png")
    args = parser.parse_args()

    try:
        if args.file:
            data = read_from_file(args.file)
        elif args.sample:
            data = SAMPLE
        else:
            data = read_from_keyboard()
    except (OSError, ValueError) as error:
        print(f"Input error: {error}")
        sys.exit(1)

    run(data, args.image)


if __name__ == "__main__":
    main()