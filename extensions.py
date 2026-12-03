"""Optional extensions; these are not the basic SJF algorithm."""
from core import finish


def predict_bursts(actual, tau0, alpha=0.5):
    """Exponential averaging: tau(n+1) = alpha*t(n) + (1-alpha)*tau(n)."""
    predictions = [tau0]
    for burst in actual:
        predictions.append(alpha * burst + (1 - alpha) * predictions[-1])
    return predictions


def sjf_aging(processes, k=1.0):
    """SJF with aging: effective priority = BT - k * waiting time."""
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

        p = min(ready, key=lambda x: (x.bt - k * (time - x.at), x.at, x.pid))
        start = time
        time += p.bt
        finish(p, time)
        completed += 1
        gantt.append((p.pid, start, time))

    return gantt


STARVATION_DATA = [(0, 1), (1, 10)] + [(t, 1) for t in range(1, 9)]
