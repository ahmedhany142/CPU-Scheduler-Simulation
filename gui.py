import tkinter as tk
from tkinter import ttk, messagebox
import copy
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from scheduler import Process

# ============================================================
# Dark Mode Colors
# ============================================================
BG        = "#1E1E2E"
BG2       = "#2A2A3E"
BG3       = "#313145"
ACCENT    = "#7C6AF7"
ACCENT2   = "#5A4FCF"
FG        = "#E0E0F0"
FG2       = "#9090B0"
RED       = "#E74C6F"
GREEN     = "#3DDC97"
GREEN2    = "#2BB87A"
HEADER_BG = "#12121F"

PROCESS_COLORS = [
    "#7C6AF7", "#3DDC97", "#F7A23E", "#E74C6F",
    "#4FC3F7", "#FFD166", "#06D6A0", "#EF476F",
    "#A78BFA", "#34D399"
]

# ============================================================
# الخوارزميات — ترجع (procs, gantt)
# ============================================================

def run_fcfs(processes):
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda x: x.arrival_time)
    t, gantt = 0, []
    for p in procs:
        if t < p.arrival_time:
            gantt.append(("idle", t, p.arrival_time))
            t = p.arrival_time
        gantt.append((p.pid, t, t + p.burst_time))
        t += p.burst_time
        p.completion_time = t
        p.turnaround_time = t - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
    return procs, gantt

def run_sjf(processes):
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda x: x.arrival_time)
    n, done, t, completed, gantt = len(procs), [False]*len(procs), 0, 0, []
    while completed < n:
        idx, mn = -1, float('inf')
        for i in range(n):
            if not done[i] and procs[i].arrival_time <= t and procs[i].burst_time < mn:
                mn, idx = procs[i].burst_time, i
        if idx == -1:
            nxt = min((p.arrival_time for i, p in enumerate(procs) if not done[i]), default=t+1)
            gantt.append(("idle", t, nxt)); t = nxt
        else:
            gantt.append((procs[idx].pid, t, t + procs[idx].burst_time))
            t += procs[idx].burst_time
            procs[idx].completion_time = t
            procs[idx].turnaround_time = t - procs[idx].arrival_time
            procs[idx].waiting_time = procs[idx].turnaround_time - procs[idx].burst_time
            done[idx] = True; completed += 1
    return procs, gantt

def run_round_robin(processes, tq):
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda x: x.arrival_time)
    for p in procs: p.remaining_time = p.burst_time
    n, queue, t, completed, idx, gantt = len(procs), [], 0, 0, 0, []
    if idx < n and procs[idx].arrival_time <= t:
        queue.append(idx); idx += 1
    while completed < n:
        if not queue:
            nxt = min((procs[i].arrival_time for i in range(n) if procs[i].remaining_time > 0), default=t+1)
            gantt.append(("idle", t, nxt)); t = nxt
            while idx < n and procs[idx].arrival_time <= t: queue.append(idx); idx += 1
            continue
        i = queue.pop(0)
        run = min(procs[i].remaining_time, tq)
        gantt.append((procs[i].pid, t, t + run)); t += run
        procs[i].remaining_time -= run
        while idx < n and procs[idx].arrival_time <= t: queue.append(idx); idx += 1
        if procs[i].remaining_time == 0:
            procs[i].completion_time = t
            procs[i].turnaround_time = t - procs[i].arrival_time
            procs[i].waiting_time = procs[i].turnaround_time - procs[i].burst_time
            completed += 1
        else:
            queue.append(i)
    return procs, gantt

def run_srtf(processes):
    """Shortest Remaining Time First — Preemptive SJF"""
    procs = copy.deepcopy(processes)
    for p in procs:
        p.remaining_time = p.burst_time

    n = len(procs)
    done = [False] * n
    t = 0
    completed = 0
    gantt = []
    prev_pid = None

    while completed < n:
        idx, mn = -1, float('inf')
        for i in range(n):
            if not done[i] and procs[i].arrival_time <= t and procs[i].remaining_time < mn:
                mn, idx = procs[i].remaining_time, i

        if idx == -1:
            # CPU idle
            nxt = min((procs[i].arrival_time for i in range(n) if not done[i]), default=t+1)
            if gantt and gantt[-1][0] == "idle":
                gantt[-1] = ("idle", gantt[-1][1], nxt)
            else:
                gantt.append(("idle", t, nxt))
            t = nxt
            prev_pid = None
        else:
            # دمج الـ segments المتتالية لنفس الـ process في الـ Gantt
            if gantt and gantt[-1][0] == procs[idx].pid:
                gantt[-1] = (procs[idx].pid, gantt[-1][1], t + 1)
            else:
                gantt.append((procs[idx].pid, t, t + 1))
            procs[idx].remaining_time -= 1
            t += 1
            if procs[idx].remaining_time == 0:
                procs[idx].completion_time = t
                procs[idx].turnaround_time = t - procs[idx].arrival_time
                procs[idx].waiting_time = procs[idx].turnaround_time - procs[idx].burst_time
                done[idx] = True
                completed += 1

    return procs, gantt

# ============================================================
# GUI
# ============================================================

class SchedulerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CPU Scheduler Simulation")
        self.geometry("1150x780")
        self.resizable(True, True)
        self.configure(bg=BG)

        self.process_rows = []
        self.pid_counter  = 1

        self._apply_dark_ttk()
        self._build_ui()

        self._add_process()
        self._add_process()
        self._add_process()

    # --------------------------------------------------------
    # Dark ttk theme
    # --------------------------------------------------------
    def _apply_dark_ttk(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook",     background=BG2, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG3, foreground=FG2,
                        font=("Segoe UI", 10), padding=[14, 6])
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "white")])
        style.configure("Dark.Treeview",
                        background=BG2, foreground=FG,
                        fieldbackground=BG2, rowheight=26,
                        font=("Segoe UI", 10))
        style.configure("Dark.Treeview.Heading",
                        background=BG3, foreground=FG,
                        font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Dark.Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "white")])
        style.configure("Vertical.TScrollbar",
                        background=BG3, troughcolor=BG2,
                        arrowcolor=FG2, borderwidth=0)

    # --------------------------------------------------------
    # Build UI
    # --------------------------------------------------------
    def _build_ui(self):
        hdr = tk.Frame(self, bg=HEADER_BG, pady=14)
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text="CPU Scheduler Simulation",
                 font=("Segoe UI", 17, "bold"), fg=FG, bg=HEADER_BG).pack()
        tk.Label(hdr, text="OS Scheduling Algorithms Visualizer",
                 font=("Segoe UI", 9), fg=FG2, bg=HEADER_BG).pack()

        main = tk.Frame(self, bg=BG)
        main.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        left = tk.Frame(main, bg=BG, width=350)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))
        left.pack_propagate(False)

        right = tk.Frame(main, bg=BG2,
                         highlightbackground="#3A3A5A", highlightthickness=1)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_left(left)
        self._build_right(right)

    def _build_left(self, parent):
        sec = self._section(parent, "Algorithm")
        self.algo_var = tk.StringVar(value="fcfs")
        algos = [
            ("FCFS — First Come First Serve",           "fcfs"),
            ("SJF — Shortest Job First (Non-Preemptive)", "sjf"),
            ("Round Robin",                              "rr"),
            ("SRTF — Shortest Remaining Time First",     "srtf"),
            ("Run ALL (Compare)",                        "all"),
        ]
        for text, val in algos:
            tk.Radiobutton(sec, text=text, variable=self.algo_var, value=val,
                           bg=BG2, activebackground=BG2, fg=FG,
                           selectcolor=BG3, activeforeground=FG,
                           font=("Segoe UI", 10),
                           command=self._on_algo_change).pack(anchor="w", pady=2)

        # Time Quantum
        self.tq_frame = tk.Frame(parent, bg=BG)
        tk.Label(self.tq_frame, text="Time Quantum:", bg=BG, fg=FG2,
                 font=("Segoe UI", 10)).pack(side=tk.LEFT)
        self.tq_var = tk.IntVar(value=2)
        tk.Spinbox(self.tq_frame, from_=1, to=100, textvariable=self.tq_var,
                   width=5, font=("Segoe UI", 10),
                   bg=BG3, fg=FG, buttonbackground=BG3,
                   insertbackground=FG, relief=tk.FLAT).pack(side=tk.LEFT, padx=8)
        self.tq_frame.pack_forget()

        # Processes section
        sec2 = self._section(parent, "Processes")
        self.headers_frame = tk.Frame(sec2, bg=BG2)
        self.headers_frame.pack(fill=tk.X, pady=(0, 4))
        self._build_headers()

        cf = tk.Frame(sec2, bg=BG2)
        cf.pack(fill=tk.BOTH, expand=True)
        self.proc_canvas = tk.Canvas(cf, bg=BG2, highlightthickness=0, height=220)
        sb = ttk.Scrollbar(cf, orient="vertical", command=self.proc_canvas.yview)
        self.proc_canvas.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.proc_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.proc_inner = tk.Frame(self.proc_canvas, bg=BG2)
        self.proc_canvas.create_window((0, 0), window=self.proc_inner, anchor="nw")
        self.proc_inner.bind("<Configure>", lambda e: self.proc_canvas.configure(
            scrollregion=self.proc_canvas.bbox("all")))

        btn_row = tk.Frame(sec2, bg=BG2)
        btn_row.pack(fill=tk.X, pady=(8, 0))
        tk.Button(btn_row, text="+ Add Process", command=self._add_process,
                  bg=BG3, fg=ACCENT, relief=tk.FLAT,
                  font=("Segoe UI", 10), padx=10, pady=5,
                  activebackground=BG3, activeforeground=ACCENT,
                  cursor="hand2").pack(side=tk.LEFT)
        tk.Button(btn_row, text="↺ Reset All", command=self._reset_all,
                  bg=BG3, fg=RED, relief=tk.FLAT,
                  font=("Segoe UI", 10), padx=10, pady=5,
                  activebackground=BG3, activeforeground=RED,
                  cursor="hand2").pack(side=tk.RIGHT)

        tk.Button(parent, text="▶  Run Simulation", command=self._run,
                  bg=GREEN, fg="#0D1117", font=("Segoe UI", 12, "bold"),
                  relief=tk.FLAT, padx=16, pady=11,
                  activebackground=GREEN2, activeforeground="#0D1117",
                  cursor="hand2").pack(fill=tk.X, pady=(12, 0))

    def _build_headers(self):
        for w in self.headers_frame.winfo_children():
            w.destroy()
        cols   = ["PID", "Arrival", "Burst", ""]
        widths = [40,    65,        65,      28]
        for col, w in zip(cols, widths):
            tk.Label(self.headers_frame, text=col, width=w//7,
                     font=("Segoe UI", 9, "bold"), bg=BG2, fg=FG2).pack(side=tk.LEFT, padx=3)

    def _build_right(self, parent):
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.gantt_tab   = tk.Frame(self.notebook, bg=BG2)
        self.results_tab = tk.Frame(self.notebook, bg=BG2)
        self.notebook.add(self.gantt_tab,   text="  Gantt Chart  ")
        self.notebook.add(self.results_tab, text="  Results Table  ")

        self._build_gantt_tab()
        self._build_results_tab()

    def _build_gantt_tab(self):
        plt.style.use("dark_background")
        self.fig, _ = plt.subplots(figsize=(7, 4))
        self.fig.patch.set_facecolor(BG2)
        self.fig.gca().set_visible(False)
        self.gantt_canvas = FigureCanvasTkAgg(self.fig, master=self.gantt_tab)
        self.gantt_canvas.get_tk_widget().configure(bg=BG2)
        self.gantt_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _build_results_tab(self):
        cols = ("PID", "Arrival", "Burst", "Completion", "Turnaround", "Waiting")
        frame = tk.Frame(self.results_tab, bg=BG2)
        frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.tree = ttk.Treeview(frame, columns=cols, show="headings",
                                 style="Dark.Treeview")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=100, anchor="center")
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.summary_var = tk.StringVar()
        tk.Label(self.results_tab, textvariable=self.summary_var,
                 font=("Segoe UI", 10), bg=BG2, fg=FG2,
                 justify=tk.LEFT).pack(anchor="w", padx=12, pady=6)

    # --------------------------------------------------------
    def _section(self, parent, title):
        frame = tk.LabelFrame(parent, text=f"  {title}  ",
                              font=("Segoe UI", 10, "bold"),
                              bg=BG2, fg=ACCENT,
                              relief=tk.GROOVE, bd=1, padx=8, pady=6)
        frame.pack(fill=tk.X, pady=(0, 10))
        return frame

    # --------------------------------------------------------
    def _add_process(self):
        color = PROCESS_COLORS[(self.pid_counter - 1) % len(PROCESS_COLORS)]
        row_frame = tk.Frame(self.proc_inner, bg=BG2)
        row_frame.pack(fill=tk.X, pady=2)

        tk.Label(row_frame, text=f"P{self.pid_counter}", width=4,
                 font=("Segoe UI", 10, "bold"),
                 bg=color, fg="white").pack(side=tk.LEFT, padx=(0, 4))

        arrival_var = tk.IntVar(value=0)
        burst_var   = tk.IntVar(value=1)

        sp_kw = dict(bg=BG3, fg=FG, buttonbackground=BG3,
                     insertbackground=FG, relief=tk.FLAT, font=("Segoe UI", 10))

        tk.Spinbox(row_frame, from_=0, to=999, textvariable=arrival_var,
                   width=7, **sp_kw).pack(side=tk.LEFT, padx=3)
        tk.Spinbox(row_frame, from_=1, to=999, textvariable=burst_var,
                   width=7, **sp_kw).pack(side=tk.LEFT, padx=3)

        row = {
            "frame":   row_frame,
            "pid":     f"P{self.pid_counter}",
            "arrival": arrival_var,
            "burst":   burst_var,
        }

        def remove(r=row):
            r["frame"].destroy()
            self.process_rows.remove(r)

        row["remove"] = remove
        tk.Button(row_frame, text="×", command=remove,
                  font=("Segoe UI", 11), bg=BG2, fg=RED,
                  relief=tk.FLAT, padx=4,
                  activebackground=BG2, activeforeground=RED).pack(side=tk.LEFT, padx=2)

        self.process_rows.append(row)
        self.pid_counter += 1

    # --------------------------------------------------------
    def _reset_all(self):
        for row in list(self.process_rows):
            row["frame"].destroy()
        self.process_rows.clear()
        self.pid_counter = 1

        self.algo_var.set("fcfs")
        self.tq_frame.pack_forget()
        self.tq_var.set(2)
        self._build_headers()

        self.fig.clear()
        self.fig.patch.set_facecolor(BG2)
        self.gantt_canvas.draw()

        for row in self.tree.get_children():
            self.tree.delete(row)
        self.summary_var.set("")

        self._add_process()
        self._add_process()
        self._add_process()

    # --------------------------------------------------------
    def _on_algo_change(self):
        algo = self.algo_var.get()
        if algo in ("rr", "all"):
            self.tq_frame.pack(fill=tk.X, pady=(0, 8))
        else:
            self.tq_frame.pack_forget()

    # --------------------------------------------------------
    def _collect_processes(self):
        procs = []
        for row in self.process_rows:
            try:
                arr = row["arrival"].get()
                bst = row["burst"].get()
                if bst < 1: raise ValueError
            except Exception:
                messagebox.showerror("Error", f"قيم غلط في {row['pid']}")
                return None
            procs.append(Process(row["pid"], arr, bst))
        return procs

    # --------------------------------------------------------
    def _run(self):
        if not self.process_rows:
            messagebox.showwarning("Warning", "أضف بروسيس واحد على الأقل")
            return
        procs = self._collect_processes()
        if procs is None: return

        algo = self.algo_var.get()
        tq   = self.tq_var.get()
        results = []

        if algo == "fcfs":
            results.append(("FCFS", *run_fcfs(procs)))
        elif algo == "sjf":
            results.append(("SJF — Non-Preemptive", *run_sjf(procs)))
        elif algo == "rr":
            results.append((f"Round Robin (Q={tq})", *run_round_robin(procs, tq)))
        elif algo == "srtf":
            results.append(("SRTF — Shortest Remaining Time First", *run_srtf(procs)))
        elif algo == "all":
            results.append(("FCFS",                               *run_fcfs(procs)))
            results.append(("SJF — Non-Preemptive",              *run_sjf(procs)))
            results.append(("SRTF — Shortest Remaining Time First", *run_srtf(procs)))
            results.append((f"Round Robin (Q={tq})",             *run_round_robin(procs, tq)))

        self._draw_gantt(results)
        self._fill_table(results)
        self.notebook.select(0)

    # --------------------------------------------------------
    def _draw_gantt(self, results):
        self.fig.clear()
        self.fig.patch.set_facecolor(BG2)
        n = len(results)
        self.fig.set_size_inches(7, max(3, n * 2.2))

        all_pids  = sorted(set(p.pid for _, procs, _ in results for p in procs))
        color_map = {pid: PROCESS_COLORS[i % len(PROCESS_COLORS)]
                     for i, pid in enumerate(all_pids)}
        color_map["idle"] = "#3A3A5A"

        for row_idx, (label, procs, gantt) in enumerate(results):
            ax = self.fig.add_subplot(n, 1, row_idx + 1)
            ax.set_facecolor(BG3)

            for seg in gantt:
                pid, start, end = seg
                color = color_map.get(pid, "#555")
                ax.barh(0, end - start, left=start, height=0.55,
                        color=color, edgecolor=BG2, linewidth=1)
                if end - start >= 1:
                    mid = start + (end - start) / 2
                    ax.text(mid, 0, pid, ha="center", va="center",
                            fontsize=8, fontweight="bold",
                            color=FG2 if pid == "idle" else "white")

            ticks = sorted(set(s for _, s, _ in gantt) | {gantt[-1][2]})
            ax.set_xticks(ticks)
            ax.set_xticklabels([str(t) for t in ticks], fontsize=7, color=FG2)
            ax.set_yticks([])
            ax.set_title(label, fontsize=9, fontweight="bold",
                         loc="left", pad=4, color=FG)
            for spine in ax.spines.values():
                spine.set_edgecolor("#3A3A5A")

        patches = [mpatches.Patch(color=color_map[pid], label=pid) for pid in all_pids]
        patches.append(mpatches.Patch(color=color_map["idle"], label="idle"))
        self.fig.legend(handles=patches, loc="lower center",
                        ncol=min(len(patches), 6), fontsize=8,
                        frameon=False, bbox_to_anchor=(0.5, 0), labelcolor=FG)

        self.fig.tight_layout(rect=[0, 0.06, 1, 1])
        self.gantt_canvas.draw()

    # --------------------------------------------------------
    def _fill_table(self, results):
        for row in self.tree.get_children():
            self.tree.delete(row)

        summary_lines = []
        for label, procs, _ in results:
            self.tree.insert("", "end",
                             values=(f"── {label} ──", "", "", "", "", ""),
                             tags=("header",))
            self.tree.tag_configure("header", background=BG3,
                                    foreground=ACCENT,
                                    font=("Segoe UI", 10, "bold"))
            total_wt = total_tat = 0
            for p in procs:
                self.tree.insert("", "end", values=(
                    p.pid, p.arrival_time, p.burst_time,
                    p.completion_time, p.turnaround_time, p.waiting_time
                ))
                total_wt  += p.waiting_time
                total_tat += p.turnaround_time
            n = len(procs)
            summary_lines.append(
                f"{label}:  Avg Wait = {total_wt/n:.2f}  |  Avg Turnaround = {total_tat/n:.2f}"
            )
            self.tree.insert("", "end", values=("", "", "", "", "", ""))

        self.summary_var.set("\n".join(summary_lines))


# ============================================================
if __name__ == "__main__":
    app = SchedulerApp()
    app.mainloop()