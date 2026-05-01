import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt

class Process:
    def __init__(self, pid, at, bt, pr):
        self.pid = pid
        self.at = at
        self.bt = bt
        self.remaining = bt
        self.pr = pr
        self.ct = 0
        self.wt = 0
        self.tat = 0

# ---------------- Algorithms ----------------

def fcfs(processes):
    processes.sort(key=lambda x: x.at)
    time = 0
    gantt = []

    for p in processes:
        if time < p.at:
            time = p.at
        start = time
        time += p.bt
        p.ct = time
        gantt.append((p.pid, start, time))

    return gantt

def sjf(processes):
    time = 0
    completed = []
    ready = []
    gantt = []
    processes.sort(key=lambda x: x.at)

    while len(completed) < len(processes):
        for p in processes:
            if p.at <= time and p not in ready and p not in completed:
                ready.append(p)

        if ready:
            ready.sort(key=lambda x: x.bt)
            p = ready.pop(0)
            start = time
            time += p.bt
            p.ct = time
            completed.append(p)
            gantt.append((p.pid, start, time))
        else:
            time += 1

    return gantt

def round_robin(processes, tq=2):
    time = 0
    queue = []
    gantt = []
    processes.sort(key=lambda x: x.at)

    while True:
        for p in processes:
            if p.at <= time and p not in queue and p.remaining > 0:
                queue.append(p)

        if not queue:
            break

        p = queue.pop(0)
        start = time

        exec_time = min(tq, p.remaining)
        time += exec_time
        p.remaining -= exec_time

        gantt.append((p.pid, start, time))

        for proc in processes:
            if proc.at <= time and proc not in queue and proc.remaining > 0 and proc != p:
                queue.append(proc)

        if p.remaining > 0:
            queue.append(p)
        else:
            p.ct = time

    return gantt

def priority_sched(processes):
    time = 0
    completed = []
    ready = []
    gantt = []

    while len(completed) < len(processes):
        for p in processes:
            if p.at <= time and p not in ready and p not in completed:
                ready.append(p)

        if ready:
            ready.sort(key=lambda x: x.pr)
            p = ready.pop(0)
            start = time
            time += p.bt
            p.ct = time
            completed.append(p)
            gantt.append((p.pid, start, time))
        else:
            time += 1

    return gantt

# ---------------- Dynamic Selector ----------------

def choose_algorithm(processes):
    ready = [p for p in processes if p.remaining > 0]

    if not ready:
        return "FCFS"

    avg_bt = sum(p.remaining for p in ready) / len(ready)

    # Dynamic conditions
    if avg_bt <= 4:
        return "SJF"
    elif len(ready) >= 3:
        return "RR"
    elif any(p.pr == 1 for p in ready):
        return "PRIORITY"
    else:
        return "FCFS"

# ---------------- Metrics ----------------

def calculate_metrics(processes):
    total_wt, total_tat = 0, 0
    for p in processes:
        p.tat = p.ct - p.at
        p.wt = p.tat - p.bt
        total_wt += p.wt
        total_tat += p.tat

    return total_wt / len(processes), total_tat / len(processes)

# ---------------- Gantt Chart ----------------

def draw_gantt(gantt):
    fig, ax = plt.subplots()

    for pid, start, end in gantt:
        ax.barh(1, end - start, left=start)
        ax.text((start + end)/2, 1, f"P{pid}", ha='center', va='center', color='white')

    ax.set_yticks([])
    ax.set_xlabel("Time")
    ax.set_title("Gantt Chart")
    plt.show()

# ---------------- GUI ----------------

processes = []

def add_process():
    try:
        pid = int(entry_pid.get())
        at = int(entry_at.get())
        bt = int(entry_bt.get())
        pr = int(entry_pr.get())

        processes.append(Process(pid, at, bt, pr))
        listbox.insert(tk.END, f"P{pid} AT:{at} BT:{bt} PR:{pr}")

    except:
        messagebox.showerror("Error", "Invalid Input")

def run_scheduler():
    if not processes:
        return

    log_box.delete(0, tk.END)

    time = 0
    procs = [Process(p.pid, p.at, p.bt, p.pr) for p in processes]
    gantt = []

    while any(p.remaining > 0 for p in procs):

        algo = choose_algorithm(procs)
        log_box.insert(tk.END, f"Time {time}: {algo}")

        available = [p for p in procs if p.at <= time and p.remaining > 0]

        if not available:
            time += 1
            continue

        if algo == "SJF":
            p = min(available, key=lambda x: x.remaining)
            exec_time = p.remaining

        elif algo == "RR":
            p = available[0]
            exec_time = min(2, p.remaining)

        elif algo == "PRIORITY":
            p = min(available, key=lambda x: x.pr)
            exec_time = p.remaining

        else:  # FCFS
            p = min(available, key=lambda x: x.at)
            exec_time = p.remaining

        start = time
        time += exec_time
        p.remaining -= exec_time

        gantt.append((p.pid, start, time))

        if p.remaining == 0:
            p.ct = time

    avg_wt, avg_tat = calculate_metrics(procs)

    result_label.config(
        text=f"Dynamic Scheduling | Avg WT: {avg_wt:.2f} | Avg TAT: {avg_tat:.2f}"
    )

    draw_gantt(gantt)

def clear_all():
    processes.clear()
    listbox.delete(0, tk.END)
    log_box.delete(0, tk.END)
    result_label.config(text="")

# GUI Layout
root = tk.Tk()
root.title("Adaptive Scheduler Simulator")
root.geometry("700x500")

# Title
tk.Label(
    root,
    text="Adaptive CPU Scheduler",
    font=("Arial", 16, "bold")
).grid(row=0, column=0, columnspan=4, pady=10)

# Labels
tk.Label(root, text="PID").grid(row=1, column=0)
tk.Label(root, text="Arrival").grid(row=1, column=1)
tk.Label(root, text="Burst").grid(row=1, column=2)
tk.Label(root, text="Priority").grid(row=1, column=3)

# Entry boxes
entry_pid = tk.Entry(root)
entry_at = tk.Entry(root)
entry_bt = tk.Entry(root)
entry_pr = tk.Entry(root)

entry_pid.grid(row=2, column=0)
entry_at.grid(row=2, column=1)
entry_bt.grid(row=2, column=2)
entry_pr.grid(row=2, column=3)

tk.Button(root, text="Add Process", command=add_process).grid(row=3, column=0, pady=10)
tk.Button(root, text="Run Scheduler", command=run_scheduler).grid(row=3, column=1, pady=10)
tk.Button(root, text="Clear", command=clear_all).grid(row=3, column=2, pady=10)

# Process list
listbox = tk.Listbox(root, width=60, height=8)
listbox.grid(row=4, column=0, columnspan=4)

# Result
result_label = tk.Label(root, text="")
result_label.grid(row=5, column=0, columnspan=4, pady=10)

# Logs
log_box = tk.Listbox(root, width=60, height=6)
log_box.grid(row=6, column=0, columnspan=4)

root.mainloop()