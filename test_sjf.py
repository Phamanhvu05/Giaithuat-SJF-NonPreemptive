"""19 tests for the SJF project. Run: python test_sjf.py or pytest -v."""
import os
import random
import tempfile

from core import make_processes, sjf_non_preemptive, sjf_heap, averages
from compare import fcfs, srtf, evaluate, count_preemptions
from extensions import predict_bursts, sjf_aging, STARVATION_DATA
from main import read_from_file


def run(data, algo=sjf_non_preemptive):
    processes = make_processes(data)
    gantt = algo(processes)
    return processes, gantt


def order(gantt):
    return [pid for pid, _, _ in gantt]


def avg2(processes):
    wt, tat = averages(processes)
    return round(wt, 2), round(tat, 2)


def test_1_bai_mau():
    procs, gantt = run([(0, 7), (2, 4), (4, 1), (5, 4)])
    assert order(gantt) == [1, 3, 2, 4]
    assert [p.ct for p in procs] == [7, 12, 8, 16]
    assert [p.wt for p in procs] == [0, 6, 3, 7]
    assert avg2(procs) == (4.00, 8.00)


def test_2_cpu_idle():
    procs, gantt = run([(0, 2), (10, 3)])
    assert gantt == [(1, 0, 2), (None, 2, 10), (2, 10, 13)]
    assert avg2(procs) == (0.00, 2.50)


def test_3_tat_ca_at_bang_0():
    procs, gantt = run([(0, 6), (0, 8), (0, 7), (0, 3)])
    assert order(gantt) == [4, 1, 3, 2]
    assert avg2(procs) == (7.00, 13.00)


def test_4_hoa_burst_time():
    procs, gantt = run([(0, 3), (1, 2), (2, 2)])
    assert order(gantt) == [1, 2, 3]
    assert avg2(procs) == (1.67, 4.00)


def test_5_mot_tien_trinh_den_muon():
    procs, gantt = run([(5, 4)])
    assert gantt == [(None, 0, 5), (1, 5, 9)]
    assert (procs[0].ct, procs[0].tat, procs[0].wt) == (9, 4, 0)


def test_6_hoa_ca_bt_va_at_thi_xet_pid():
    procs, gantt = run([(0, 2), (1, 3), (1, 3)])
    assert order(gantt) == [1, 2, 3]


def test_7_khong_ngat_khi_co_tien_trinh_ngan_den_sau():
    procs, gantt = run([(0, 8), (1, 1)])
    assert gantt == [(1, 0, 8), (2, 8, 9)]
    assert avg2(procs) == (3.50, 8.00)


def check_invariants(procs, gantt, preemptive=False):
    by_pid = {p.pid: p for p in procs}
    for p in procs:
        assert p.done
        assert p.tat == p.ct - p.at
        assert p.wt == p.tat - p.bt
        assert p.wt >= 0
    for (_, _, e1), (_, s2, _) in zip(gantt, gantt[1:]):
        assert e1 == s2
    for pid, start, end in gantt:
        assert end > start
        if pid is not None:
            assert start >= by_pid[pid].at
            if not preemptive:
                assert end - start == by_pid[pid].bt
    if preemptive:
        for p in procs:
            assert sum(end - start for pid, start, end in gantt if pid == p.pid) == p.bt
    assert sum(p.tat for p in procs) - sum(p.wt for p in procs) == sum(p.bt for p in procs)


def random_data(rng):
    n = rng.randint(1, 15)
    return [(rng.randint(0, 25), rng.randint(1, 12)) for _ in range(n)]


def test_8_tinh_chat_sjf_ngau_nhien():
    rng = random.Random(1)
    for _ in range(300):
        procs, gantt = run(random_data(rng))
        check_invariants(procs, gantt)


def test_9_heap_giong_ban_thuong():
    rng = random.Random(42)
    for _ in range(300):
        data = random_data(rng)
        a, ga = run(data, sjf_non_preemptive)
        b, gb = run(data, sjf_heap)
        assert ga == gb
        assert [p.ct for p in a] == [p.ct for p in b]


def test_10_tinh_chat_fcfs_va_srtf_ngau_nhien():
    rng = random.Random(7)
    for _ in range(200):
        data = random_data(rng)
        p1, g1 = run(data, fcfs)
        check_invariants(p1, g1)
        p2, g2 = run(data, srtf)
        check_invariants(p2, g2, preemptive=True)


def test_11_sjf_toi_uu_khi_tat_ca_den_cung_luc():
    rng = random.Random(3)
    for _ in range(200):
        data = [(0, rng.randint(1, 12)) for _ in range(rng.randint(1, 8))]
        wt_sjf = evaluate(sjf_non_preemptive, data)[1]
        wt_fcfs = evaluate(fcfs, data)[1]
        assert wt_sjf <= wt_fcfs + 1e-9


def test_12_srtf_khong_te_hon_sjf_khong_ngat():
    rng = random.Random(11)
    for _ in range(300):
        data = random_data(rng)
        assert evaluate(srtf, data)[1] <= evaluate(sjf_non_preemptive, data)[1] + 1e-9


def test_13_so_sanh_bai_mau():
    data = [(0, 7), (2, 4), (4, 1), (5, 4)]
    assert round(evaluate(fcfs, data)[1], 2) == 4.75
    assert round(evaluate(sjf_non_preemptive, data)[1], 2) == 4.00
    gantt, wt, tat = evaluate(srtf, data)
    assert (round(wt, 2), round(tat, 2)) == (3.00, 7.00)
    assert count_preemptions(gantt) == 2


def test_14_hieu_ung_convoy():
    data = [(0, 24), (0, 3), (0, 3)]
    assert evaluate(fcfs, data)[1] == 17.0
    assert evaluate(sjf_non_preemptive, data)[1] == 3.0


def test_15_sjf_khong_luon_hon_fcfs():
    data = [(0, 20), (1, 2), (2, 2), (3, 2), (4, 2)]
    assert round(evaluate(fcfs, data)[1], 2) == 16.40
    assert round(evaluate(sjf_non_preemptive, data)[1], 2) == 16.40
    assert round(evaluate(srtf, data)[1], 2) == 2.80


def test_16_du_doan_burst_time():
    result = predict_bursts([6, 4, 6, 4, 13, 13, 13], tau0=10, alpha=0.5)
    assert result == [10, 8.0, 6.0, 6.0, 5.0, 9.0, 11.0, 12.0]


def test_17_aging_chong_starvation():
    p0, _ = run(STARVATION_DATA, sjf_non_preemptive)
    assert p0[1].wt == 8
    p_k0 = make_processes(STARVATION_DATA)
    sjf_aging(p_k0, k=0)
    assert [p.ct for p in p_k0] == [p.ct for p in p0]
    p_k2 = make_processes(STARVATION_DATA)
    sjf_aging(p_k2, k=2)
    assert p_k2[1].wt == 5


def _write_tmp(content):
    f = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
    f.write(content)
    f.close()
    return f.name


def test_18_doc_file_hop_le():
    path = _write_tmp("# comment\n0 7\n\n2 4\n")
    try:
        assert read_from_file(path) == [(0, 7), (2, 4)]
    finally:
        os.remove(path)


def test_19_doc_file_sai_phai_bao_loi():
    for content in ["0\n", "a b\n", "0 0\n", "-1 3\n", "# comment only\n"]:
        path = _write_tmp(content)
        try:
            try:
                read_from_file(path)
            except ValueError:
                continue
            raise AssertionError(f"Expected an error for: {content!r}")
        finally:
            os.remove(path)


if __name__ == "__main__":
    names = sorted((name for name in globals() if name.startswith("test_")),
                   key=lambda name: int(name.split("_")[1]))
    failed = 0
    for name in names:
        try:
            globals()[name]()
            print(f"[PASS] {name}")
        except AssertionError as error:
            failed += 1
            print(f"[FAIL] {name}: {error}")
    print(f"\nTotal: {len(names)} tests, {len(names) - failed} passed, {failed} failed")
    raise SystemExit(1 if failed else 0)
