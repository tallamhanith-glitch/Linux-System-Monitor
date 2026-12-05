# Linux System Monitor

A Linux system monitoring application developed using **Python, Tkinter, Bash Shell Scripting, and Linux commands**.

The application monitors system resources and provides two different interfaces:

1. **Python GUI** – A graphical dashboard developed using Python Tkinter.
2. **Terminal GUI** – An interactive terminal-based dashboard developed entirely using Bash scripting and Linux terminal commands.

Both interfaces use the same Bash monitoring scripts to collect system information.

## Features

### System Monitoring

- CPU utilization monitoring
- CPU core information
- Memory usage monitoring
- Disk storage monitoring
- Network download and upload speed
- Live process monitoring
- System information display

### Python GUI (`main.py`)

- Graphical dashboard using Tkinter
- CPU, Memory, Disk and Network monitoring cards
- Monitoring menu and output panel
- Project information section
- Live system monitoring

### Terminal GUI (`monitor.sh`)

- Interactive terminal-based dashboard
- Four live monitoring cards
- CPU, Memory, Disk and Network readings
- Monitoring menu with keyboard selection
- Detailed monitoring output inside the dashboard
- Project information panel
- Automatic dashboard refresh
- Color-coded terminal interface

## Technologies Used

- Linux
- Bash Shell Scripting
- Python 3
- Tkinter
- Linux system utilities
- ANSI escape sequences
- `tput` for terminal control
- `/proc` filesystem

## Project Architecture

The project uses two interfaces connected to a common set of monitoring scripts.

```text
             LINUX SYSTEM MONITOR
                      |
          +-----------+-----------+
          |                       |
     Python GUI               Terminal GUI
      main.py                  monitor.sh
          |                       |
          +-----------+-----------+
                      |
              Bash Monitoring
                  Scripts
                      |
       +--------------+--------------+
       |       |       |       |      |
      CPU   Memory   Disk   Network  Other
                                    Monitors
```

## Project Structure

```text
Linux-System-Monitor/
│
├── main.py
├── monitor.sh
├── README.md
├── .gitignore
│
└── scripts/
    ├── cpu.sh
    ├── memory.sh
    ├── disk.sh
    ├── network.sh
    ├── processes.sh
    └── system.sh
```

## Requirements

- Linux operating system
- Bash shell
- Python 3
- Tkinter (for the Python GUI)
- Standard Linux utilities used by the monitoring scripts
- Terminal supporting ANSI colors and cursor positioning (for the Terminal GUI)

## How to Run

### 1. Clone the Repository

```bash
git clone https://github.com/tallamanith-glitch/Linux-System-Monitor.git
```

Navigate into the project directory:

```bash
cd Linux-System-Monitor
```

### 2. Run the Python GUI

```bash
python3 main.py
```

### 3. Run the Terminal GUI

Make the script executable:

```bash
chmod +x monitor.sh
```

Launch the terminal interface:

```bash
./monitor.sh
```

## Terminal GUI Controls

| Key | Function |
|---|---|
| 1 | CPU Monitor |
| 2 | Memory Monitor |
| 3 | Disk Monitor |
| 4 | Network Monitor |
| 5 | Process Monitor |
| 6 | System Information |
| Q | Exit |

The terminal dashboard automatically refreshes monitoring information every 10 seconds.

## Monitoring Scripts

| Script | Function |
|---|---|
| `cpu.sh` | Collects CPU utilization and core information |
| `memory.sh` | Collects memory usage information |
| `disk.sh` | Monitors disk storage |
| `network.sh` | Collects network traffic and transfer speeds |
| `processes.sh` | Displays process statistics and top processes |
| `system.sh` | Displays operating system and system information |

## Project Objective

The objective of this project is to develop a Linux system monitoring application that demonstrates the use of Bash scripting, Linux commands, system information files, and Python-based graphical interfaces.

It also demonstrates how Linux system monitoring functionality can be presented through both graphical and terminal-based interfaces.

## Future Improvements

- Visual CPU, Memory and Disk utilization bars
- Improved terminal keyboard navigation
- Enhanced monitoring output formatting
- Additional system performance metrics
- Improved error handling and terminal resizing support

---

**Project:** Linux System Monitor  
**Course:** ECE 084 – Embedded Linux  
**Assessment:** CA-2  
**Submitted To:** Dr. Swapnil Bagwari
