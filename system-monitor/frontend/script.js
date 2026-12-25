const REFRESH_INTERVAL_MS = 4000;
const MAX_HISTORY_POINTS = 20;

let previousNetwork = null;
let previousTimestampMs = null;
let cpuChart = null;
let memoryChart = null;

function createLineChart(canvasId, label, borderColor, fillColor) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof Chart === "undefined") {
        return null;
    }

    return new Chart(canvas.getContext("2d"), {
        type: "line",
        data: {
            labels: [],
            datasets: [
                {
                    label,
                    data: [],
                    borderColor,
                    backgroundColor: fillColor,
                    borderWidth: 2,
                    tension: 0.25,
                    fill: true,
                    pointRadius: 2.5,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    ticks: {
                        callback: (value) => `${value}%`,
                    },
                },
                x: {
                    ticks: {
                        maxTicksLimit: 8,
                    },
                },
            },
            plugins: {
                legend: {
                    display: false,
                },
            },
        },
    });
}

function pushChartPoint(chart, timeLabel, value) {
    if (!chart) {
        return;
    }

    chart.data.labels.push(timeLabel);
    chart.data.datasets[0].data.push(value);

    if (chart.data.labels.length > MAX_HISTORY_POINTS) {
        chart.data.labels.shift();
        chart.data.datasets[0].data.shift();
    }

    chart.update("none");
}

function setProgressBar(elementId, percent, warningThreshold, criticalThreshold) {
    const bar = document.getElementById(elementId);
    if (!bar) {
        return;
    }

    const clamped = Math.max(0, Math.min(100, percent));
    bar.style.width = `${clamped}%`;
    bar.classList.remove("warning", "critical");

    if (criticalThreshold !== null && clamped > criticalThreshold) {
        bar.classList.add("critical");
    } else if (warningThreshold !== null && clamped > warningThreshold) {
        bar.classList.add("warning");
    }
}

function setSystemStatus(isOnline) {
    const badge = document.getElementById("system-status");
    const statusText = document.getElementById("status-text");

    if (isOnline) {
        badge.classList.remove("status-offline");
        badge.classList.add("status-online");
        statusText.textContent = "Online";
    } else {
        badge.classList.remove("status-online");
        badge.classList.add("status-offline");
        statusText.textContent = "Offline";
    }
}

function renderMetrics(data) {
    const timeLabel = new Date().toLocaleTimeString();

    // System info & uptime
    document.getElementById("sys-hostname").textContent = data.system.hostname;
    document.getElementById("sys-os").textContent = `${data.system.os} ${data.system.os_release}`;
    document.getElementById("sys-arch").textContent = data.system.architecture;
    document.getElementById("sys-cores").textContent =
        `${data.cpu.cores_logical} logical (${data.cpu.cores_physical} physical)`;
    document.getElementById("sys-python").textContent = data.system.python_version;
    document.getElementById("sys-uptime").textContent = data.uptime.formatted;

    // CPU
    document.getElementById("cpu-percent").textContent = `${data.cpu.percent}%`;
    document.getElementById("cpu-detail").textContent =
        `${data.cpu.cores_logical} logical cores monitored`;
    setProgressBar("cpu-bar", data.cpu.percent, 80, 95);

    // Memory
    document.getElementById("mem-percent").textContent = `${data.memory.percent}%`;
    document.getElementById("mem-detail").textContent =
        `${data.memory.used_gb} GB used of ${data.memory.total_gb} GB`;
    setProgressBar("mem-bar", data.memory.percent, 85, 95);

    // Disk
    document.getElementById("disk-percent").textContent = `${data.disk.percent}%`;
    document.getElementById("disk-detail").textContent =
        `${data.disk.used_gb} GB used of ${data.disk.total_gb} GB (${data.disk.path})`;
    setProgressBar("disk-bar", data.disk.percent, 80, 90);

    // Network
    document.getElementById("net-upload").textContent = `${data.network.mb_sent} MB`;
    document.getElementById("net-download").textContent = `${data.network.mb_recv} MB`;

    const nowMs = Date.now();
    if (previousNetwork && previousTimestampMs) {
        const elapsedSeconds = Math.max(0.5, (nowMs - previousTimestampMs) / 1000);
        const upKbps = Math.max(
            0,
            ((data.network.bytes_sent - previousNetwork.bytes_sent) / 1024 / elapsedSeconds)
        ).toFixed(1);
        const downKbps = Math.max(
            0,
            ((data.network.bytes_recv - previousNetwork.bytes_recv) / 1024 / elapsedSeconds)
        ).toFixed(1);
        document.getElementById("net-rate").textContent = `${upKbps} KB/s up / ${downKbps} KB/s down`;
    } else {
        document.getElementById("net-rate").textContent = "Calculating...";
    }

    previousNetwork = data.network;
    previousTimestampMs = nowMs;

    // Charts
    pushChartPoint(cpuChart, timeLabel, data.cpu.percent);
    pushChartPoint(memoryChart, timeLabel, data.memory.percent);

    // Last updated timestamp
    document.getElementById("last-updated").textContent = `Last updated: ${timeLabel}`;
}

function renderAlerts(alertsPayload) {
    const container = document.getElementById("alerts-container");
    const alerts = alertsPayload.alerts || [];

    if (alerts.length === 0) {
        container.innerHTML =
            '<div class="alert-empty">All systems normal. No threshold alerts active.</div>';
        return;
    }

    container.innerHTML = "";
    alerts.forEach((alert) => {
        const item = document.createElement("div");
        const severityClass = alert.severity === "critical" ? "alert-critical" : "alert-warning";
        item.className = `alert-item ${severityClass}`;

        const messageSpan = document.createElement("span");
        messageSpan.textContent = alert.message;

        const badgeSpan = document.createElement("span");
        badgeSpan.className = "alert-badge";
        badgeSpan.textContent = alert.severity;

        item.appendChild(messageSpan);
        item.appendChild(badgeSpan);
        container.appendChild(item);
    });
}

function renderOfflineState() {
    setSystemStatus(false);
    const container = document.getElementById("alerts-container");
    container.innerHTML =
        '<div class="alert-item alert-critical"><span>Unable to reach monitoring backend (/api/metrics). Check if the Flask service is running.</span><span class="alert-badge">offline</span></div>';
}

async function refreshDashboard() {
    try {
        const [metricsRes, alertsRes] = await Promise.all([
            fetch("/api/metrics"),
            fetch("/api/alerts"),
        ]);

        if (!metricsRes.ok || !alertsRes.ok) {
            throw new Error("Backend returned a non-OK response");
        }

        const metricsData = await metricsRes.json();
        const alertsData = await alertsRes.json();

        setSystemStatus(true);
        renderMetrics(metricsData);
        renderAlerts(alertsData);
    } catch (error) {
        console.error("Dashboard refresh error:", error);
        renderOfflineState();
    }
}

document.addEventListener("DOMContentLoaded", () => {
    cpuChart = createLineChart(
        "cpuChart",
        "CPU Usage (%)",
        "#2563eb",
        "rgba(37, 99, 235, 0.14)"
    );
    memoryChart = createLineChart(
        "memoryChart",
        "Memory Usage (%)",
        "#0d9488",
        "rgba(13, 148, 136, 0.14)"
    );

    const refreshBtn = document.getElementById("refresh-btn");
    if (refreshBtn) {
        refreshBtn.addEventListener("click", refreshDashboard);
    }

    refreshDashboard();
    setInterval(refreshDashboard, REFRESH_INTERVAL_MS);
});
