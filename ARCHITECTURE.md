# System Architecture - Cyber Range Lab SIEM

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CYBER RANGE LAB ARCHITECTURE                   │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────┐
│   ATTACK GENERATION      │
│   (5 Scenarios)          │
│                          │
│ • SSH Attacks            │
│ • Privilege Escalation   │
│ • Malware Signatures     │
│ • Web Attacks            │
│ • Lateral Movement       │
└──────────┬───────────────┘
           │ Logs (UDP Syslog)
           ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    SYSLOG SERVER (UDP:10514)                         │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ • Receives logs via UDP socket                                │  │
│  │ • Parses syslog format (RFC 3164)                            │  │
│  │ • Extracts hostname, service, message                        │  │
│  │ • Stores in SQLite database                                  │  │
│  └────────────────┬─────────────────────────────────────────────┘  │
└─────────────────┼──────────────────────────────────────────────────┘
                  │
                  ▼
┌──────────────────────────────────────────────────────────────────────┐
│              SQLite DATABASE (siem/siem.db)                          │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ LOGS Table                                                     │  │
│  │ ├─ log_id (PK)                                                │  │
│  │ ├─ timestamp                                                  │  │
│  │ ├─ hostname                                                   │  │
│  │ ├─ service (sshd, sudo, httpd, etc.)                        │  │
│  │ ├─ message (raw log text)                                    │  │
│  │ └─ severity                                                   │  │
│  │                                                                │  │
│  │ ALERTS Table                                                  │  │
│  │ ├─ alert_id (PK)                                             │  │
│  │ ├─ timestamp                                                  │  │
│  │ ├─ rule_name (SSH_BRUTE_FORCE, PRIVILEGE_ESCALATION, etc.) │  │
│  │ ├─ severity (CRITICAL, HIGH, MEDIUM)                        │  │
│  │ ├─ message (detection reason)                               │  │
│  │ └─ source_log (linked to LOGS table)                        │  │
│  └────────────────┬─────────────────────────────────────────────┘  │
└─────────────────┼──────────────────────────────────────────────────┘
                  │
         ┌────────┴────────┐
         ▼                 ▼
    ┌─────────────┐  ┌──────────────────────┐
    │ DETECTOR    │  │ FLASK DASHBOARD      │
    │ (Rules)     │  │ (Web UI)             │
    │             │  │                      │
    │ 10 Rules:   │  │ Routes:              │
    │ • SSH       │  │ • GET / (dashboard)  │
    │ • Priv Esc  │  │ • /api/alerts        │
    │ • Malware   │  │ • /api/logs          │
    │ • SQLi      │  │ • /api/stats         │
    │ • XSS       │  │ • /api/health        │
    │ • ...       │  │                      │
    └─────────────┘  │ Port: 5000           │
         │           └──────────────────────┘
         │                   ▲
         └───────────────────┘
              Alerts & Logs
         (Read from Database)

┌──────────────────────────────────────────────────────────────────────┐
│                     USER INTERFACES                                  │
│                                                                      │
│  Web Dashboard: http://localhost:5000                              │
│  ├─ Real-time alerts (auto-refresh every 10 sec)                 │
│  ├─ Alert counts by severity                                      │
│  ├─ Recent logs viewer                                            │
│  ├─ Detection statistics                                          │
│  └─ JSON API endpoints for integrations                           │
│                                                                      │
│  CLI Tools:                                                         │
│  ├─ python -m siem.syslog_server (start receiver)                │
│  ├─ python -m siem.detector (run detection)                      │
│  ├─ python log_generator.orchestrator (run attacks)              │
│  └─ sqlite3 siem/siem.db (query database directly)              │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
Attack Generator
      │
      │ (Sends malicious syslog messages)
      │
      ▼
┌─────────────────────┐
│  UDP Socket         │
│  Port 10514         │
│  (Syslog Server)    │
└──────────┬──────────┘
           │
           │ (Parse & extract fields)
           │
           ▼
┌─────────────────────┐
│  SQLite: LOGS       │
│  (Stores all logs)  │
└──────────┬──────────┘
           │
           │ (Read logs periodically)
           │
           ▼
┌─────────────────────────────────┐
│  Detection Engine               │
│  (10 Sigma-inspired rules)      │
└──────────┬──────────────────────┘
           │
           │ (If rule triggered)
           │
           ▼
┌─────────────────────────┐
│  SQLite: ALERTS         │
│  (Stores detections)    │
└──────────┬──────────────┘
           │
           │ (Query & display)
           │
           ▼
┌─────────────────────────────────┐
│  Flask Dashboard                │
│  (Web UI / JSON API)            │
└─────────────────────────────────┘
           │
           │ (Browser displays)
           │
           ▼
    Human Operator
    (Reviews alerts)
```

---

## Component Details

### 1. **Syslog Server** (`siem/syslog_server.py`)
- **Protocol:** UDP (stateless, fast)
- **Port:** 10514 (non-privileged)
- **Format:** RFC 3164 Syslog
- **Processing:**
  ```
  Raw: <134>Dec 18 10:29:16 server sshd[1234]: Failed password...
       │        │ │  │ │       │      │        │ └─ Message
       │        │ │  │ │       │      │        └─ Process ID
       │        │ │  │ │       │      └─ Service
       │        │ │  │ │       └─ Hostname
       │        └─┴──┴─┘ Time
       └─ Priority (facility + severity)
  
  Parsed: {
    timestamp: 2026-12-18 10:29:16,
    hostname: server,
    service: sshd,
    message: Failed password for user admin...
  }
  ```
- **Stored:** SQLite LOGS table

### 2. **Detection Engine** (`siem/detector.py`)
- **Architecture:** Rules-based (not ML)
- **Detection Method:** Pattern matching + thresholds
- **Rules:** 10 total (see VALIDATION_REPORT.md)
- **Execution:** Scan last 100 logs, check each rule
- **Output:** Triggered alerts → SQLite ALERTS table

**Example Rule Logic:**
```python
SSH_BRUTE_FORCE Rule:
  Input: Last 100 logs
  Filter: logs where service=="sshd" AND message contains "Failed password"
  Count: If count >= 5
    → Alert: HIGH | SSH_BRUTE_FORCE | "6 failed logins detected"
```

### 3. **Flask Dashboard** (`siem/app.py`)
- **Framework:** Flask 3.0.0
- **Port:** 5000
- **Routes:**
  ```
  GET  /              → Dashboard HTML (auto-refresh every 10s)
  GET  /api/alerts    → JSON: Recent alerts (limit 50)
  GET  /api/logs      → JSON: Recent logs (limit 50)
  GET  /api/stats     → JSON: Alert counts by rule
  GET  /api/health    → JSON: System status
  ```
- **Frontend:** Jinja2 template + Bootstrap CSS + vanilla JavaScript

### 4. **Database Schema** (`siem/database.py`)

**LOGS Table:**
```sql
CREATE TABLE logs (
  log_id INTEGER PRIMARY KEY AUTOINCREMENT,
  timestamp DATETIME,
  hostname TEXT,
  service TEXT,
  message TEXT,
  severity TEXT
);
```

**ALERTS Table:**
```sql
CREATE TABLE alerts (
  alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
  timestamp DATETIME,
  rule_name TEXT,
  severity TEXT,
  message TEXT,
  source_log TEXT
);
```

---

## Attack Simulation Flow

```
┌──────────────────────────────────────────────┐
│  log_generator/orchestrator.py               │
│  (Master controller for all attacks)         │
└────────────────────┬─────────────────────────┘
                     │
        ┌────────────┼────────────┬─────────────┬─────────────┐
        ▼            ▼            ▼             ▼             ▼
   SSH Attacks   Priv Esc    Malware      Web Attacks    Lateral
                                                         Movement
        │            │            │             │             │
        └────────────┼────────────┼─────────────┼─────────────┘
                     │
        (All send UDP syslog to localhost:10514)
                     │
                     ▼
           Syslog Server receives
              (processed above)
```

---

## Security Boundaries

| Boundary | Protection |
|----------|-----------|
| **Network** | Localhost only (127.0.0.1) - no external access |
| **Logs** | No real data - simulated only |
| **Database** | Local file - SQLite (no network exposure) |
| **Web UI** | No authentication (lab only, not production) |
| **Credentials** | None hardcoded - only in Docker env |

---

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| **Logs/sec** | ~10 (test), 100+ (burst) | UDP is fast |
| **Alert Latency** | <1 second | Rule scan is fast |
| **Database Size** | ~1-5 MB | Depends on log retention |
| **Memory Usage** | ~50 MB | Python + Flask |
| **CPU Usage** | <5% | Idle, spikes on scan |

---

## Deployment Topology (Future)

```
Production Version:
                                       
┌──────────────────────────────────────┐
│   Multiple Endpoints                 │
│   (Windows, Linux)                   │
└────────────────┬─────────────────────┘
                 │ (Syslog / Filebeat)
                 │
                 ▼
         ┌───────────────┐
         │  Log Shipper  │
         │  (Rsyslog)    │
         └───────┬───────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │  SIEM Cluster             │
    │  (Python/Elasticsearch)   │
    └────────────────┬───────────┘
                     │
         ┌───────────┼───────────┐
         ▼           ▼           ▼
    Rules Engine  Correlator  Alerter
         │           │           │
         └───────────┼───────────┘
                     │
                     ▼
         ┌────────────────────┐
         │  Elasticsearch     │
         │  (Indexer)         │
         └────────────────────┘
                     │
                     ▼
         ┌────────────────────┐
         │  Kibana / Custom UI│
         │  (Dashboards)      │
         └────────────────────┘
```

---

## Technology Stack

| Layer | Technology | Why Chosen |
|-------|-----------|-----------|
| **Language** | Python 3.8+ | Easy to learn, strong libraries |
| **Web Framework** | Flask | Lightweight, no magic |
| **Database** | SQLite | File-based, no setup needed |
| **Networking** | UDP Sockets | Stateless, fast (like real syslog) |
| **Frontend** | Jinja2 + Bootstrap | Simple, responsive, no JS framework bloat |
| **Protocols** | RFC 3164 Syslog | Industry standard |
| **Containerization** | Docker Compose | (Phase 1) - reproducible lab |
| **Detection** | Rules-based | Interpretable, easy to debug |
| **Testing** | pytest | (Phase 5+) - validation scripts |

---

## Lessons Learned (Architecture)

1. **UDP > TCP for Logs**  
   Real syslog uses UDP because logs should never block.  
   Trade-off: Some logs may drop under extreme load.

2. **SQLite Is Enough**  
   No need for Postgres/MySQL for <1M logs.  
   Scale up only when you hit the limit.

3. **Polling > Pub/Sub (For Now)**  
   Detection engine polls DB every 10 seconds.  
   Production version would use message queues (Kafka, RabbitMQ).

4. **Stateless Rules > Stateful**  
   Easy to understand and debug.  
   Stateful correlation comes later.

5. **Flask for Demos, ASGI for Production**  
   Flask is fine for learning. Use Uvicorn + FastAPI for scale.

---

**Next Evolution:** Add Elasticsearch backend, alert correlation, SOAR integration, ML-based anomaly detection.
