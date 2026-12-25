# Simple Server Monitoring System – DevOps Demo

A beginner-friendly, real-time **Server Monitoring System** built with Python, Flask, `psutil`, HTML/CSS/JavaScript, Chart.js, Docker, Docker Compose, and GitHub Actions. Designed for demonstrating core DevOps and full-stack monitoring concepts in a B.Tech CSE project or presentation.

---

## 1. Project Overview

The **Server Monitoring Dashboard** continuously reads live hardware and operating system metrics from the server running the backend, exposes them through clean REST APIs, checks them against threshold rules to raise alerts, and displays everything in a real-time web dashboard that auto-refreshes every **4 seconds**.

### Monitored Metrics
- **Server Status:** Online / Offline indicator
- **CPU Usage:** Utilization percentage, progress bar, logical/physical core count, and live history chart
- **Memory (RAM) Usage:** Used vs. total GB, percentage, progress bar, and live history chart
- **Disk Usage:** Used vs. total GB, percentage, and progress bar
- **Network Statistics:** Cumulative upload/download MB and live transfer rate (KB/s)
- **Server Uptime:** Formatted system uptime since last boot
- **System Information:** Hostname, OS, CPU architecture, and Python version
- **Threshold Alerts:**
  - CPU usage `> 80%` → **Warning**
  - Memory usage `> 85%` → **Warning**
  - Disk usage `> 90%` → **Critical**

---

## 2. Architecture and Workflow

```
+---------------------------------------------------------------+
|                Web Browser (Frontend Dashboard)               |
|  index.html + style.css + script.js + Chart.js (CDN)          |
|  - Polls /api/metrics and /api/alerts every 4 seconds         |
+-------------------------------+-------------------------------+
                                | HTTP GET (JSON)
                                v
+---------------------------------------------------------------+
|               Flask Backend (backend/app.py)                  |
|  - Serves static frontend at /                                |
|  - Exposes /api/health, /api/metrics, /api/alerts             |
+-------------------------------+-------------------------------+
                                | Function calls
                                v
+---------------------------------------------------------------+
|           Metrics & Alerts Engine (backend/monitor.py)        |
|  - Uses psutil + platform + socket to read real OS metrics    |
|  - Evaluates CPU, Memory, and Disk thresholds                 |
+---------------------------------------------------------------+
```

1. The user opens `http://localhost:5000` in a browser.
2. Flask serves `frontend/index.html`, `style.css`, and `script.js`.
3. `script.js` calls `/api/metrics` and `/api/alerts` every 4 seconds.
4. `backend/monitor.py` queries the OS via `psutil` and returns JSON responses.
5. The dashboard updates progress bars, network counters, Chart.js line graphs, and alert banners.

---

## 3. Technologies Used (and Why Each DevOps Tool Matters)

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend** | Python 3.11, Flask, `psutil` | Collects real system metrics and serves REST APIs + dashboard files. |
| **Frontend** | HTML5, CSS3, JavaScript, Chart.js | Displays responsive cards, progress bars, alerts, and live line charts. |
| **Version Control** | **Git & GitHub** | Tracks every code change, lets teams collaborate safely, and hosts the source repository online. |
| **Containerization** | **Docker** | Packages the app and its exact Python dependencies into a portable container image so it runs the same way on any machine ("works on my machine" solved). |
| **Orchestration (Local)** | **Docker Compose** | Simplifies building and starting containers with a single command (`docker compose up --build`) instead of long `docker run` flags. |
| **CI/CD** | **GitHub Actions** | Automatically runs `pytest` whenever code is pushed to `main`, catching broken builds or failing tests immediately (Continuous Integration). |

---

## 4. Project Folder Structure

```text
server-monitor/
│
├── backend/
│   ├── app.py               # Flask app, static file serving, and API routes
│   ├── monitor.py           # psutil metric collector and threshold alert engine
│   └── requirements.txt     # Python dependencies (Flask, psutil, pytest)
│
├── frontend/
│   ├── index.html           # Dashboard layout
│   ├── style.css            # Clean responsive styling
│   └── script.js            # Auto-refresh logic, DOM updates, Chart.js graphs
│
├── tests/
│   └── test_api.py          # Automated pytest suite for APIs and alert rules
│
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions Continuous Integration pipeline
│
├── Dockerfile               # Blueprint to containerize the monitoring app
├── docker-compose.yml       # Single-command container build & startup config
├── .gitignore               # Files excluded from Git tracking
└── README.md                # Project documentation
```

---

## 5. Installation Instructions

### Prerequisites
- **Python 3.10+** (tested on Python 3.11)
- **Git** (for cloning / pushing to GitHub)
- **Docker Desktop** (optional, required only for running with Docker)

---

## 6. How to Run Without Docker (Windows CMD)

Running directly on Windows lets `psutil` read your **actual Windows laptop/PC metrics**:

```cmd
cd server-monitor
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
python backend\app.py
```

Open your browser and visit:
`http://localhost:5000`

To run the automated tests:
```cmd
pytest -v
```

---

## 7. How to Run Using Docker

Docker packages the Python runtime, Flask, `psutil`, and frontend assets into an isolated image. This makes the monitoring app **portable**: anyone with Docker can build and run the exact same environment on Windows, macOS, or Linux without installing Python or managing virtual environments.

Start the application using Docker Compose:
```cmd
cd server-monitor
docker compose up --build
```

Then open `http://localhost:5000` in your browser.

To stop the container:
```cmd
docker compose down
```

### Important Limitation: Container vs. Host Metrics in Docker
When running inside a Docker container, `psutil` reads metrics from **inside the container's isolated environment** (and on Windows/macOS, Docker runs inside a lightweight Linux VM):
- **OS & Hostname** will report Linux and the container ID instead of Windows.
- **CPU, Memory, Disk, and Uptime** reflect the container / Docker Linux VM limits rather than the entire Windows host machine.

**Demo Recommendation:**
- Run `python backend\app.py` directly on your laptop when demonstrating real Windows host metrics (CPU spikes, local RAM, C: drive usage).
- Run `docker compose up --build` to demonstrate containerization, portability, and single-command startup.

---

## 8. API Endpoint Explanations

### `GET /api/health`
Checks whether the Flask backend is running.

**Example Response (`200 OK`):**
```json
{
  "service": "server-monitoring-backend",
  "status": "healthy",
  "timestamp": "2026-12-03T14:30:00+00:00"
}
```

### `GET /api/metrics`
Returns live CPU, memory, disk, network, uptime, and system metadata.

**Example Response (`200 OK`):**
```json
{
  "status": "online",
  "timestamp": "2026-12-03T14:30:04+00:00",
  "cpu": { "percent": 18.4, "cores_logical": 8, "cores_physical": 4 },
  "memory": { "total_gb": 16.0, "used_gb": 9.2, "available_gb": 6.8, "percent": 57.5 },
  "disk": { "path": "C:\\", "total_gb": 475.8, "used_gb": 210.4, "free_gb": 265.4, "percent": 44.2 },
  "network": { "bytes_sent": 10485760, "bytes_recv": 52428800, "mb_sent": 10.0, "mb_recv": 50.0 },
  "uptime": { "seconds": 15420, "formatted": "4h 17m 0s" },
  "system": { "hostname": "STUDENT-PC", "os": "Windows", "os_release": "11", "architecture": "AMD64", "python_version": "3.11.1" }
}
```

### `GET /api/alerts`
Evaluates active threshold rules and returns any active warnings or critical alerts.

**Example Response (`200 OK`):**
```json
{
  "status": "ok",
  "count": 0,
  "alerts": [],
  "thresholds": {
    "cpu_warning": 80.0,
    "memory_warning": 85.0,
    "disk_critical": 90.0
  },
  "timestamp": "2026-12-03T14:30:04+00:00"
}
```

---

## 9. How GitHub Actions Works (Basic CI)

The workflow file at `.github/workflows/ci.yml` implements **Continuous Integration (CI)**:
1. **Trigger:** Runs automatically whenever code is pushed to the `main` branch.
2. **Checkout & Setup:** Spins up an `ubuntu-latest` runner, checks out the code, and installs Python 3.11.
3. **Install Dependencies:** Runs `pip install -r backend/requirements.txt`.
4. **Automated Testing:** Runs `pytest -v` to verify that the Flask app starts, all endpoints return HTTP 200 with valid JSON, and alert threshold rules trigger properly.
5. **Status Report:** Displays a green checkmark or red failure badge on GitHub so you know immediately if a commit broke the project.

---

## 10. Screenshots

After running the application locally or with Docker, capture screenshots for your project report:

1. **Dashboard Overview:** `http://localhost:5000` showing Online status, metric cards, and live Chart.js graphs.
2. **Alert State:** Dashboard displaying a Warning/Critical alert banner when CPU/RAM/Disk crosses thresholds.
3. **Docker Compose Running:** Terminal output of `docker compose up --build`.
4. **GitHub Actions CI Passing:** Green build check in the **Actions** tab on GitHub.

---

## 11. Limitations and Possible Future Improvements

### Current Limitations
- Monitors a single local machine/container at a time (no multi-server agent aggregation).
- Stores chart history only in browser memory (history resets when the page reloads).
- Inside Docker, `psutil` reports container/VM metrics rather than the full host OS on Windows/macOS.

### Future Improvements
- Persist historical metrics in SQLite or PostgreSQL for 24-hour/7-day trend views.
- Add email, Slack, or Discord webhook notifications when an alert triggers.
- Add basic authentication (login) before exposing the dashboard over a network.
- Expand monitoring to track top running processes (`psutil.process_iter`).
