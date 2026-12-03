"""Core algorithm: SJF Non-Preemptive."""
from dataclasses import dataclass
import heapq


@dataclass
class Process:
    pid: int
    at: int
    bt: int
    ct: int = 0
    tat: int = 0
    wt: int = 0
    done: bool = False


def pick_next(processes, time):
    """Choose the ready unfinished process with the smallest (BT, AT, PID)."""
    ready = [p for p in processes if not p.done and p.at <= time]
    if not ready:
        return None
    return min(ready, key=lambda p: (p.bt, p.at, p.pid))


def finish(process, time):
    """Set completion time and calculate turnaround/waiting time."""
    process.ct = time
    process.tat = process.ct - process.at
    process.wt = process.tat - process.bt
    process.done = True


def sjf_non_preemptive(processes):
    """Run SJF Non-Preemptive. Gantt: [(pid or None, start, end), ...]."""
    gantt = []
    time = 0
    completed = 0
    n = len(processes)

    while completed < n:
        process = pick_next(processes, time)

        if process is None:
            next_arrival = min(p.at for p in processes if not p.done)
            gantt.append((None, time, next_arrival))
            time = next_arrival
            continue

        start = time
        time += process.bt
        finish(process, time)
        completed += 1
        gantt.append((process.pid, start, time))

    return gantt


def sjf_heap(processes):
    """SJF implementation using a min-heap; result matches sjf_non_preemptive."""
    order = sorted(processes, key=lambda p: (p.at, p.pid))
    heap = []
    gantt = []
    i = time = completed = 0
    n = len(order)

    while completed < n:
        while i < n and order[i].at <= time:
            p = order[i]
            heapq.heappush(heap, (p.bt, p.at, p.pid, p))
            i += 1

        if not heap:
            next_arrival = order[i].at
            gantt.append((None, time, next_arrival))
            time = next_arrival
            continue

        _, _, _, process = heapq.heappop(heap)
        start = time
        time += process.bt
        finish(process, time)
        completed += 1
        gantt.append((process.pid, start, time))

    return gantt


def make_processes(data):
    """Create Process objects from [(AT, BT), ...], assigning PID from 1."""
    return [Process(pid=i + 1, at=at, bt=bt) for i, (at, bt) in enumerate(data)]


def averages(processes):
    """Return (average waiting time, average turnaround time)."""
    if not processes:
        return 0.0, 0.0
    n = len(processes)
    return (
        sum(p.wt for p in processes) / n,
        sum(p.tat for p in processes) / n,
    )
