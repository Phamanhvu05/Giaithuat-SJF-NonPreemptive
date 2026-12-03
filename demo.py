"""Concise demonstration script (5 scenes). Run: python demo.py [--pause]."""
import sys

from core import make_processes, sjf_non_preemptive
from display import print_table, print_gantt, draw_gantt
from compare import compare, evaluate, srtf, count_preemptions
from extensions import predict_bursts, sjf_aging, STARVATION_DATA
import test_sjf

PAUSE = "--pause" in sys.argv
MAIN_SAMPLE = [(0, 6), (1, 4), (2, 2), (4, 4), (12, 3), (20, 2)]


def scene(title):
    if PAUSE:
        input("\n[Press Enter to continue] ")
    print("\n" + "=" * 62)
    print(title)
    print("=" * 62)


def run_case(data, image=None):
    processes = make_processes(data)
    gantt = sjf_non_preemptive(processes)
    print("Input data (AT, BT):", data)
    print_table(processes)
    print_gantt(gantt)
    if image and draw_gantt(gantt, image):
        print(f"\nGantt chart saved: {image}")


def run_test_summary():
    names = sorted((name for name in dir(test_sjf) if name.startswith("test_")),
                   key=lambda name: int(name.split("_")[1]))
    failed = []
    for name in names:
        try:
            getattr(test_sjf, name)()
        except Exception as error:
            failed.append((name, error))

    for name, error in failed:
        print(f"[FAIL] {name}: {error}")
    print(f"Unit tests result: {len(names) - len(failed)}/{len(names)} passed")


def main():
    scene("Scene 1: Main sample (tie-break & CPU idle)")
    run_case(MAIN_SAMPLE, image="gantt_detailed.png")

    scene("Scene 2: Non-preemptive behavior")
    run_case([(0, 8), (1, 1)])

    scene("Scene 3: Compare FCFS, SJF Non-Preemptive and SRTF")
    for title, data in [
        ("Main sample (6 processes)", MAIN_SAMPLE),
        ("Convoy effect", [(0, 24), (0, 3), (0, 3)]),
        ("Long process arrives first", [(0, 20), (1, 2), (2, 2), (3, 2), (4, 2)]),
    ]:
        print(f"\n{title}: {data}")
        compare(data)
    gantt, _, _ = evaluate(srtf, [(0, 7), (2, 4), (4, 1), (5, 4)])
    print(f"\nSRTF preemptions on classic 4-process sample: {count_preemptions(gantt)}")

    scene("Scene 4: Extensions (Aging & Burst-time prediction)")
    for k in (0, 2):
        processes = make_processes(STARVATION_DATA)
        sjf_aging(processes, k)
        print(f"Aging k = {k}: P2 (BT = 10) waits {processes[1].wt} time units")
    actual = [6, 4, 6, 4, 13, 13, 13]
    print("Burst prediction (tau0=10, alpha=0.5):", predict_bursts(actual, 10, 0.5))

    scene("Scene 5: Automated test suite")
    run_test_summary()


if __name__ == "__main__":
    main()