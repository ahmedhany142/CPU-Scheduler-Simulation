# CPU Scheduler Simulation 🖥️

A visual and interactive CPU Scheduling Algorithms simulator built with Python. This project provides both a Graphical User Interface (GUI) and a Command-Line Interface (CLI) to simulate and visualize how an Operating System schedules processes.

## ✨ Features
* **Interactive GUI:** Built with `tkinter`, featuring a modern dark-mode aesthetic.
* **Multiple Algorithms Supported:**
  * First Come First Serve (FCFS)
  * Shortest Job First (SJF) - Non-Preemptive
  * Round Robin (RR)
  * Shortest Remaining Time First (SRTF) - Preemptive SJF
* **Data Visualization:** Generates real-time Gantt Charts using `matplotlib`.
* **Detailed Metrics:** Calculates and displays Completion Time, Turnaround Time, and Waiting Time for each process.

## 🛠️ Requirements
Make sure you have Python installed, then install the required dependencies:
```bash
pip install -r requirements.txt