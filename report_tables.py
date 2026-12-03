"""Print test and algorithm-comparison tables for the report."""
from core import sjf_non_preemptive
from compare import ALGORITHMS, evaluate

TESTS = [
    ("T1", "Sample", [(0, 7), (2, 4), (4, 1), (5, 4)], "P1 > P3 > P2 > P4", 4.00, 8.00),
    ("T2", "CPU idle", [(0, 2), (10, 3)], "P1 > IDLE > P2", 0.00, 2.50),
    ("T3", "All AT = 0", [(0, 6), (0, 8), (0, 7), (0, 3)], "P4 > P1 > P3 > P2", 7.00, 13.00),
    ("T4", "Equal burst time", [(0, 3), (1, 2), (2, 2)], "P1 > P2 > P3", 1.67, 4.00),
    ("T5", "Late arrival", [(5, 4)], "IDLE > P1", 0.00, 4.00),
    ("T6", "Non-preemptive", [(0, 8), (1, 1)], "P1 > P2", 3.50, 8.00),
]

DATASETS = [
    ("A. Sample", [(0, 7), (2, 4), (4, 1), (5, 4)]),
    ("B. Convoy effect", [(0, 24), (0, 3), (0, 3)]),
    ("C. Waiting processes", [(0, 3), (1, 10), (2, 1), (3, 2)]),
    ("D. Long process arrives first", [(0, 20), (1, 2), (2, 2), (3, 2), (4, 2)]),
    ("E. Short arrives after long starts", [(0, 8), (1, 1)]),
]


def gantt_text(gantt):
    return " > ".join("IDLE" if pid is None else f"P{pid}" for pid, _, _ in gantt)


def print_test_table():
    print("SJF NON-PREEMPTIVE TEST TABLE")
    print(f"{'ID':<4}{'Test name':<26}{'Execution order':<22}{'Avg WT':>7}{'Avg TAT':>8} Result")
    print("-" * 80)
    for code, name, data, expected_order, expected_wt, expected_tat in TESTS:
        gantt, wt, tat = evaluate(sjf_non_preemptive, data)
        order = gantt_text(gantt)
        ok = order == expected_order and round(wt, 2) == expected_wt and round(tat, 2) == expected_tat
        print(f"{code:<4}{name:<26}{order:<22}{wt:>7.2f}{tat:>8.2f} {'PASS' if ok else 'FAIL'}")


def print_compare_table():
    print("\nALGORITHM COMPARISON (AVERAGE WT / AVERAGE TAT)")
    header = f"{'Dataset':<36}" + "".join(f"{name:>21}" for name, _ in ALGORITHMS)
    print(header)
    print("-" * len(header))
    for title, data in DATASETS:
        cells = ""
        for _, algo in ALGORITHMS:
            _, wt, tat = evaluate(algo, data)
            cells += f"{wt:>11.2f} /{tat:>6.2f} "
        print(f"{title:<36}{cells}")


if __name__ == "__main__":
    print_test_table()
    print_compare_table()
