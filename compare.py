"""Compare FCFS, SJF Non-Preemptive and SRTF."""
from core import sjf_non_preemptive, make_processes, finish, averages


def fcfs(processes):
    gantt = []
    time = 0
    for p in sorted(processes, key=lambda x: (x.at, x.pid)):
        if time < p.at:
            gantt.append((None, time, p.at))
            time = p.at
        start = time
        time += p.bt
        finish(p, time)
        gantt.append((p.pid, start, time))
    return gantt


def srtf(processes):
    """Shortest Remaining Time First; preemptive, simulated one time unit at a time."""
    remaining = {p.pid: p.bt for p in processes}
    gantt = []
    time = 0
    completed = 0
    n = len(processes)

    while completed < n:
        ready = [p for p in processes if not p.done and p.at <= time]
        if not ready:
            next_arrival = min(p.at for p in processes if not p.done)
            gantt.append((None, time, next_arrival))
            time = next_arrival
            continue

        p = min(ready, key=lambda x: (remaining[x.pid], x.at, x.pid))
        if gantt and gantt[-1][0] == p.pid and gantt[-1][2] == time:
            gantt[-1] = (p.pid, gantt[-1][1], time + 1)
        else:
            gantt.append((p.pid, time, time + 1))

        remaining[p.pid] -= 1
        time += 1
        if remaining[p.pid] == 0:
            finish(p, time)
            completed += 1

    return gantt


ALGORITHMS = [
    ("FCFS", fcfs),
    ("SJF Non-Preemptive", sjf_non_preemptive),
    ("SRTF", srtf),
]


def evaluate(algo, data):
    processes = make_processes(data)
    gantt = algo(processes)
    avg_wt, avg_tat = averages(processes)
    return gantt, avg_wt, avg_tat


def count_preemptions(gantt):
    seen = set()
    count = 0
    for pid, _, _ in gantt:
        if pid is None:
            continue
        if pid in seen:
            count += 1
        seen.add(pid)
    return count


def compare(data):
    print(f"{'Algorithm':<22}{'Avg WT':>8}{'Avg TAT':>9}")
    print("-" * 39)
    for name, algo in ALGORITHMS:
        _, wt, tat = evaluate(algo, data)
        print(f"{name:<22}{wt:>8.2f}{tat:>9.2f}")


if __name__ == "__main__":
    print("Sample data:")
    compare([(0, 7), (2, 4), (4, 1), (5, 4)])
    print("\nLong process arrives first, short processes arrive later:")
    compare([(0, 20), (1, 2), (2, 2), (3, 2), (4, 2)])