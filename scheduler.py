class Process:
    def __init__(self, pid, arrival_time, burst_time, priority=0):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.priority = priority
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0

def print_results(processes, algorithm_name):
    print(f"\n--- Results for {algorithm_name} ---")
    print("PID\tArrival\tBurst\tCompletion\tTurnaround\tWaiting")

    total_wt = 0
    total_tat = 0

    for p in processes:
        print(f"{p.pid}\t{p.arrival_time}\t{p.burst_time}\t{p.completion_time}\t\t{p.turnaround_time}\t\t{p.waiting_time}")
        total_wt += p.waiting_time
        total_tat += p.turnaround_time

    n = len(processes)
    print(f"\nAverage Waiting Time: {total_wt / n:.2f}")
    print(f"Average Turnaround Time: {total_tat / n:.2f}\n")

# --- Validation Helper Function ---
def get_valid_int(prompt, min_val):
    while True:
        try:
            val = int(input(prompt))
            if val >= min_val:
                return val
            print(f"Error: Please enter a number greater than or equal to {min_val}.")
        except ValueError:
            print("Invalid input! Please enter a valid integer.")

# 1. FCFS
def fcfs(processes):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    for p in processes:
        if current_time < p.arrival_time:
            current_time = p.arrival_time
        current_time += p.burst_time
        p.completion_time = current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
    print_results(processes, "FCFS (First Come First Serve)")

# 2. SJF (Non-Preemptive)
def sjf(processes):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    completed = 0
    n = len(processes)
    is_completed = [False] * n

    while completed != n:
        idx = -1
        min_burst = float('inf')
        for i in range(n):
            if processes[i].arrival_time <= current_time and not is_completed[i]:
                if processes[i].burst_time < min_burst:
                    min_burst = processes[i].burst_time
                    idx = i
        if idx != -1:
            current_time += processes[idx].burst_time
            processes[idx].completion_time = current_time
            processes[idx].turnaround_time = processes[idx].completion_time - processes[idx].arrival_time
            processes[idx].waiting_time = processes[idx].turnaround_time - processes[idx].burst_time
            is_completed[idx] = True
            completed += 1
        else:
            current_time += 1
    print_results(processes, "SJF (Shortest Job First)")

# 3. Round Robin
def round_robin(processes, time_quantum):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    completed = 0
    n = len(processes)
    queue = []

    for p in processes:
        p.remaining_time = p.burst_time

    idx = 0
    if processes[idx].arrival_time <= current_time:
        queue.append(processes[idx])
        idx += 1

    while completed != n:
        if queue:
            p = queue.pop(0)
            time_to_run = min(p.remaining_time, time_quantum)
            current_time += time_to_run
            p.remaining_time -= time_to_run

            while idx < n and processes[idx].arrival_time <= current_time:
                queue.append(processes[idx])
                idx += 1

            if p.remaining_time == 0:
                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                completed += 1
            else:
                queue.append(p)
        else:
            current_time += 1
            if idx < n and processes[idx].arrival_time <= current_time:
                queue.append(processes[idx])
                idx += 1
    print_results(processes, f"Round Robin (Quantum = {time_quantum})")

# 4. SRTF — Shortest Remaining Time First (Preemptive SJF)
def srtf(processes):
    for p in processes:
        p.remaining_time = p.burst_time

    n = len(processes)
    current_time = 0
    completed = 0
    is_completed = [False] * n

    while completed != n:
        idx = -1
        min_remaining = float('inf')
        for i in range(n):
            if (processes[i].arrival_time <= current_time and
                    not is_completed[i] and
                    processes[i].remaining_time < min_remaining):
                min_remaining = processes[i].remaining_time
                idx = i

        if idx != -1:
            processes[idx].remaining_time -= 1
            current_time += 1
            if processes[idx].remaining_time == 0:
                processes[idx].completion_time = current_time
                processes[idx].turnaround_time = current_time - processes[idx].arrival_time
                processes[idx].waiting_time = processes[idx].turnaround_time - processes[idx].burst_time
                is_completed[idx] = True
                completed += 1
        else:
            current_time += 1

    print_results(processes, "SRTF (Shortest Remaining Time First)")

