"""Display result tables and Gantt charts."""


def print_table(processes):
    print(f"\n{'PID':<6}{'AT':<6}{'BT':<6}{'CT':<6}{'TAT':<6}{'WT':<6}")
    print("-" * 36)
    for p in sorted(processes, key=lambda x: x.pid):
        print(f"{'P' + str(p.pid):<6}{p.at:<6}{p.bt:<6}{p.ct:<6}{p.tat:<6}{p.wt:<6}")

    if processes:
        avg_wt = sum(p.wt for p in processes) / len(processes)
        avg_tat = sum(p.tat for p in processes) / len(processes)
        print(f"\nAverage Waiting Time : {avg_wt:.2f}")
        print(f"Average Turnaround Time : {avg_tat:.2f}")


def _names_and_widths(gantt):
    names = ["IDLE" if pid is None else f"P{pid}" for pid, _, _ in gantt]
    widths = [max(len(name) + 2, (end - start) * 2)
              for name, (_, start, end) in zip(names, gantt)]
    return names, widths


def print_gantt(gantt):
    if not gantt:
        print("\nGantt chart: (empty)")
        return

    names, widths = _names_and_widths(gantt)
    top = "|" + "|".join(f"{name:^{width}}" for name, width in zip(names, widths)) + "|"

    labels = [" "] * (len(top) + 8)
    pos = 0
    marks = [(0, str(gantt[0][1]))]
    for (_, _, end), width in zip(gantt, widths):
        pos += width + 1
        marks.append((pos, str(end)))
    for col, value in marks:
        for k, char in enumerate(value):
            if col + k < len(labels):
                labels[col + k] = char

    print("\nGantt chart:")
    print(top)
    print("".join(labels).rstrip())


def draw_gantt(gantt, filename="gantt.png", title=None):
    """Save a graphical Gantt chart. Requires matplotlib."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib is not installed; run: pip install matplotlib)")
        return False

    if not gantt:
        print("(No Gantt data to draw)")
        return False

    fig, ax = plt.subplots(figsize=(10, 2.2))
    for pid, start, end in gantt:
        label = "IDLE" if pid is None else f"P{pid}"
        color = "#d9d9d9" if pid is None else "#8ecae6"
        ax.barh(0, end - start, left=start, height=0.6,
                color=color, edgecolor="black")
        ax.text((start + end) / 2, 0, label, ha="center", va="center")

    ticks = sorted({s for _, s, _ in gantt} | {e for _, _, e in gantt})
    ax.set_xticks(ticks)
    ax.set_yticks([])
    ax.set_xlabel("Time")
    if title:
        ax.set_title(title)
    fig.savefig(filename, bbox_inches="tight", dpi=150)
    plt.close(fig)
    return True
