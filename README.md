# SJF Non-Preemptive - Operating Systems Project

## Requirements
- Python 3.7 or newer
- Install optional libraries:
  ```bash
  pip install -r requirements.txt
  ```

## Run the program
```bash
python main.py                 # enter processes manually
python main.py --sample        # run sample P1-P4
python main.py --file input_sample.txt --image gantt.png
python demo.py                 # automatic demonstration
python demo.py --pause         # pause between demo scenes
python test_sjf.py             # run the 19 tests
pytest test_sjf.py -v          # alternative test command
python report_tables.py        # print report tables
python compare.py              # compare FCFS, SJF and SRTF
```

## Input format
Each line contains two integers: `AT BT`.
- AT (Arrival Time) must be >= 0.
- BT (Burst Time) must be >= 1.
- Blank lines and lines beginning with # are ignored.

## Rules
- One CPU; each process has one CPU burst.
- SJF Non-Preemptive never interrupts a process once it starts.
- Select only processes that have arrived and are not completed.
- Tie-break: smallest BT, then smallest AT, then smallest PID.
- CPU idle periods are stored in Gantt as `pid=None`.
- Gantt format: `(pid, start, end)`.

## Files
- `core.py`: Process model and SJF algorithms
- `display.py`: result table and Gantt chart
- `main.py`: input and program entry point
- `compare.py`: FCFS, SJF and SRTF comparison
- `extensions.py`: burst prediction and aging extensions
- `test_sjf.py`: 19 tests
- `demo.py`: presentation demonstration
- `report_tables.py`: report test/comparison tables
