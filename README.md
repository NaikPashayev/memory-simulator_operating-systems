# Memory Allocation and Management Simulator

**Student Name:** Naik Pashayev<br>
**Student ID:** 13148<br>
**Course:** Spring 2026 Principles of Operating Systems<br>
**CRN:** 20981

---

## Description

This project is a Python simulation of **contiguous memory allocation and management** in an operating system.

The program simulates how memory is allocated and deallocated dynamically using different allocation strategies. It demonstrates how fragmentation occurs and how memory holes are managed over time.

The following allocation algorithms are implemented:

* First Fit
* Next Fit
* Best Fit
* Worst Fit

The system maintains memory using a **linked list structure**, where each node represents either an allocated process or a free hole.

---

## How the program works

* Memory is initialized as a single large free block (default: 256 MB).
* Processes request memory using allocation commands.
* When a process terminates, its memory is released.
* Adjacent free memory blocks (holes) are merged automatically.
* After every operation, the system logs the current state of memory.

The program supports both:

* a **default workload**
* a **custom workload file**

---

## Files in this project

```
memory_simulator.py     -> main simulation program
README.md               -> project description
Assignment 2 Report     -> report for this assignment
```

---

## Requirements

This program uses only **Python built-in libraries**, so no additional installation is required.

Libraries used:

* argparse
* dataclasses
* typing

Make sure Python 3 is installed.

Check your version:

```bash
python3 --version
```

---

## Running the program

### Run all allocation strategies:

```bash
python3 memory_simulator.py
```

---

### Run a specific algorithm:

```bash
python3 memory_simulator.py --rule first
python3 memory_simulator.py --rule next
python3 memory_simulator.py --rule best
python3 memory_simulator.py --rule worst
```

---

### Use custom memory size:

```bash
python3 memory_simulator.py --memory 512
```

---

### Use a workload file:

```bash
python3 memory_simulator.py --workload workload.txt
```

---

## Workload Format

Example workload file:

```
get A 12
get B 20
drop A
get C 15
```

Commands:

* `get <process> <size>` → allocate memory
* `drop <process>` → deallocate memory

---

## Example Output

```
[OK] Allocate 12 MB for A using First Fit.
Memory: [0-11 A:12MB] -> [12-255 Hole:244MB]

[OK] Terminate A.
Memory: [0-255 Hole:256MB]
```

---

## Logging

After each operation, the program prints:

* success or failure message
* full memory layout
* ordered list of processes and holes

At the end of execution, a **summary** is printed including:

* total memory
* allocated memory
* free memory
* number of holes
* largest hole
* external fragmentation ratio
* failed allocations

---

## Summary

This program demonstrates:

* contiguous memory allocation
* fragmentation and hole management
* linked list implementation of memory
* comparison of allocation strategies
* real-time logging of memory state

---
