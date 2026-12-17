# 🛡️ Cyber Range Lab - Custom Python SIEM

A lightweight, custom SIEM built in Python. Learn network programming, databases, and security detection by building a real security tool on your laptop.

## What Is This?

**Think of it like a security workshop:**
- **Syslog Server** = Postal worker receiving security messages
- **SQLite Database** = Filing cabinet storing logs
- **Detection Rules** = Security guard pattern-matching
- **Flask Dashboard** = Dashboard to see alerts

You'll:
1. Build a syslog server (receives logs via UDP)
2. Write detection rules (Python functions checking for attacks)
3. Generate fake attack logs (safe simulation)
4. See alerts on a web dashboard

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+** (check: `python --version`)
- **Windows 11** (or WSL2)
- **8GB RAM** available
- **Git** (for version control)

### Setup (5 minutes)

```bash
# 1. Navigate to lab
cd cyber-range-lab

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Initialize database
python siem/database.py
```

### Run Part 1: Syslog Server

```bash
# Terminal 1: Start the syslog server
python siem/syslog_server.py
```

You'll see:
```
[Syslog Server] ✓ Listening on 127.0.0.1:10514
[Syslog Server] Waiting for logs...
```

### Send Test Logs

```bash
# Terminal 2: Send a fake log
python -c "
import socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.sendto(b'<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100', ('127.0.0.1', 10514))
print('✓ Log sent to syslog server!')
"
```

The server should print:
```
[+] Log #1: server / sshd
    Message: Failed password for user admin from 192.168.1.100...
```

### View Logs in Database

```bash
# See stored logs
sqlite3 siem/siem.db "SELECT * FROM logs LIMIT 5;"
```

---

## 🔍 Part 2: Detection Rules

The detection engine scans logs for suspicious patterns and triggers alerts.

### 5 Detection Rules

| Rule | Detects | Severity |
|------|---------|----------|
| SSH_BRUTE_FORCE | 5+ failed SSH logins in 60 sec | HIGH |
| PRIVILEGE_ESCALATION | Sudo command execution | MEDIUM |
| UNAUTHORIZED_ACCESS | Access denied (auth failure) | MEDIUM |
| SUSPICIOUS_SERVICE | Web server running as root | HIGH |
| MALWARE_SIGNATURE | Netcat backdoor / reverse shell | CRITICAL |

### Test Part 2

```bash
# Terminal 1: Start syslog server
python siem/syslog_server.py

# Terminal 2: Send 6 failed SSH login attempts
for i in {1..6}; do
  python -c "
import socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
msg = b'<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100'
sock.sendto(msg, ('127.0.0.1', 10514))
  "
  sleep 1
done

# Terminal 3: Run detection
python siem/detector.py
```

Expected output:
```
[*] Running detection rules...
[🚨 ALERT] HIGH | SSH_BRUTE_FORCE
           SSH Brute Force: 6 failed logins for user 'admin'
```

### View Alerts in Database

```bash
sqlite3 siem/siem.db "SELECT rule_name, severity, timestamp FROM alerts;"
```

---

## 🎨 Part 3: Flask Dashboard

A web UI to see alerts and logs in real-time (auto-refreshes every 10 seconds).

### Features

- **Real-time alerts** - See security detections as they happen
- **Raw logs** - Last 50 syslog messages
- **Statistics** - Alert counts by rule type
- **API endpoints** - JSON data for integrations
- **Auto-refresh** - Updates without manual refresh
- **Professional design** - Dark mode, color-coded severity

### Screenshots (What You'll See)

```
╔═══════════════════════════════════════════════════════════╗
║          Cyber Range SIEM Dashboard  🟢 RUNNING           ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║  Total Alerts: 15    Total Logs: 342    Rules: 5         ║
║                                                           ║
╠═══════════════════════════════════════════════════════════╣
║ 🚨 Recent Alerts        │  📊 Alert Statistics          ║
║ ─────────────────────── │  ──────────────────────      ║
║ 2024-01-10 15:35:00    │  SSH_BRUTE_FORCE ......... 8  ║
║ [HIGH] SSH_BRUTE_FORCE │  MALWARE_SIGNATURE ....... 2  ║
║ Failed password × 6    │  PRIVILEGE_ESCALATION ... 5  ║
║                        │  UNAUTHORIZED_ACCESS ... 3  ║
║ 2024-01-10 15:33:45    │  SUSPICIOUS_SERVICE .... 1  ║
║ [CRITICAL] MALWARE_... │                              ║
║ nc -l detected         │                              ║
╚═══════════════════════════════════════════════════════════╝
```

### Test Part 3

**Terminal 1: Start Syslog Server**
```bash
python siem/syslog_server.py
```

**Terminal 2: Start Flask Dashboard**
```bash
python siem/app.py
```

Expected output:
```
============================================================
CYBERSECURITY LAB - FLASK DASHBOARD
============================================================
[*] Starting Flask dashboard...
[*] Open browser: http://localhost:5000
[*] Press Ctrl+C to stop

 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

**Terminal 3: Send Attack Logs**
```bash
# Send 6 failed SSH logins (triggers SSH_BRUTE_FORCE alert)
for i in {1..6}; do 
  python -c "
import socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.sendto(b'<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100', ('127.0.0.1', 10514))
  "
  sleep 1
done
```

**Terminal 4: Run Detection**
```bash
python siem/detector.py
```

Expected output:
```
[*] Running detection rules...
[🚨 ALERT] HIGH | SSH_BRUTE_FORCE
           SSH Brute Force: 6 failed logins for user 'admin'
```

**Browser: View Dashboard**
1. Open: **http://localhost:5000**
2. You'll see alerts appear in real-time
3. Keep browser open (auto-refreshes every 10 seconds)

### API Endpoints

Access data programmatically:

```bash
# Get alerts as JSON
curl http://localhost:5000/api/alerts | python -m json.tool

# Get logs as JSON
curl http://localhost:5000/api/logs | python -m json.tool

# Get statistics
curl http://localhost:5000/api/stats | python -m json.tool

# Health check
curl http://localhost:5000/api/health | python -m json.tool
```

### Key Files

- `siem/app.py` - Flask application (5 routes + API endpoints)
- `siem/templates/dashboard.html` - Dashboard UI (Jinja2 template + CSS)

---

## 🔫 Part 4: Attack Log Generators

Safe, realistic attack simulations to test your SIEM detection rules.

### 5 Attack Scenarios

| Scenario | What It Simulates | Triggers Rule |
|----------|------------------|--------------|
| **SSH Attacks** | Brute force, invalid users, suspicious logins | SSH_BRUTE_FORCE |
| **Privilege Escalation** | Sudo command execution, failed escalation | PRIVILEGE_ESCALATION |
| **Malware** | Netcat backdoors, reverse shells, cron jobs | MALWARE_SIGNATURE |
| **Web Attacks** | SQL injection, path traversal, XSS | (logs only) |
| **Lateral Movement** | Unusual IPs, port scanning, data exfiltration | (alerts only) |

### Test All 5 Attack Scenarios

**Terminal 1: Syslog Server**
```bash
python siem/syslog_server.py
```

**Terminal 2: Flask Dashboard**
```bash
python siem/app.py
```

Then open: **http://localhost:5000**

**Terminal 3: Run All Attacks**
```bash
cd log_generator
python orchestrator.py
```

Expected: Attacks run, then:
```
[1/5] SSH Attacks...
[+] Sent: Failed password for user admin...
[+] Sent: Failed password for user admin...
[+] Sent: Failed password for user admin...
...
[2/5] Privilege Escalation Attacks...
...
[✓] ALL ATTACK SIMULATIONS COMPLETE
```

**Watch Dashboard:**
- Alerts appear in real-time
- 🔴 RED alerts = CRITICAL/HIGH severity
- 🟡 YELLOW = MEDIUM
- Logs populate the table

### Run Individual Attack Scenarios

```bash
# Just SSH attacks
python ssh_attacks.py

# Just privilege escalation
python privesc.py

# Just malware signatures
python malware.py

# Just web attacks
python web_attacks.py

# Just lateral movement
python lateral_movement.py
```

### Attack Examples

**SSH Brute Force:**
```
Failed password for user admin from 192.168.1.100
Failed password for user admin from 192.168.1.100
Failed password for user admin from 192.168.1.100
Failed password for user admin from 192.168.1.100
Failed password for user admin from 192.168.1.100
Failed password for user admin from 192.168.1.100
→ ALERT: SSH_BRUTE_FORCE (HIGH)
```

**Privilege Escalation:**
```
user1 : TTY=pts/0 ; USER=root ; COMMAND=cat /etc/shadow
→ ALERT: PRIVILEGE_ESCALATION (MEDIUM)
```

**Malware Signature:**
```
bash[5678]: COMMAND='nc -l -p 4444 -e /bin/sh'
→ ALERT: MALWARE_SIGNATURE (CRITICAL)
```

### Key Files

- `log_generator/ssh_attacks.py` - SSH scenarios
- `log_generator/privesc.py` - Sudo escalation
- `log_generator/malware.py` - Backdoor/reverse shell
- `log_generator/web_attacks.py` - SQLi, XSS, path traversal
- `log_generator/lateral_movement.py` - Network reconnaissance
- `log_generator/orchestrator.py` - Run all scenarios

## 📁 Project Structure

```
cyber-range-lab/
├── siem/                   # Your custom SIEM code
│   ├── __init__.py
│   ├── database.py         # SQLite setup & queries
│   ├── syslog_server.py    # UDP log receiver
│   ├── detector.py         # Detection rules (Phase 2)
│   ├── app.py              # Flask dashboard (Phase 3)
│   └── siem.db             # SQLite database (auto-created)
├── log_generator/          # Attack log generators (Phase 4)
│   ├── ssh_attacks.py
│   ├── privesc.py
│   └── malware.py
├── logs/                   # Raw log files
├── requirements.txt        # Python dependencies
├── notes_learning.md       # Learning notes
├── README.md              # This file
└── .claude/               # Claude Code instructions
```

## 🎯 Lab Components

| Component | Role | Port |
|-----------|------|------|
| **Syslog Server** | Receives logs via UDP | 10514 |
| **SQLite Database** | Stores logs & alerts | (file-based) |
| **Flask Dashboard** | Web UI to see alerts | 5000 (Phase 3) |

## 📚 Learning Path (Phase by Phase)

### Phase 1: Foundation ✅
- [x] Project structure
- [x] Database design (SQLite)
- [x] Git repository setup

### Phase 2: Syslog Server 🔄 (In Progress)
- [x] Part 1: Syslog server receives logs
- [ ] Part 2: Detection rules (5 patterns)
- [ ] Part 3: Flask dashboard (web UI)
- [ ] Part 4: Attack log generators

### Phase 3: Testing & Validation
- [ ] Test server with fake logs
- [ ] Measure detection accuracy
- [ ] Create validation report

### Phase 4: GitHub & Portfolio
- [ ] Push to GitHub (private)
- [ ] Write professional README
- [ ] Document lessons learned

## 🔐 Security Notes

- **Network**: Listens only on localhost (127.0.0.1) - safe
- **Logs**: Fake only—no real attacks or malware
- **Database**: Stored locally in `siem/siem.db` - private

## 🐛 Troubleshooting

### "Port already in use"
```bash
# Find what's using port 10514
# Windows: netstat -ano | findstr :10514
# Linux: lsof -i :10514

# Use a different port in syslog_server.py
# Change: server.port = 10515
```

### "ModuleNotFoundError: No module named 'flask'"
```bash
# Install dependencies
pip install -r requirements.txt
```

### "Database locked"
- Close other terminals using the database
- Delete `siem/siem.db` and restart (loses data, but fixes lock)

### Python version too old
- Check: `python --version`
- Need: Python 3.8 or newer
- Install from python.org

## 📖 Resources

- Wazuh Docs: https://documentation.wazuh.com
- MITRE ATT&CK: https://attack.mitre.org
- Sigma Rules: https://github.com/SigmaHQ/sigma

## 🎓 For Job Interviews

This lab shows:
- ✅ You understand real SIEM architecture
- ✅ You can write detections (not just alerts)
- ✅ You know log analysis workflow
- ✅ GitHub shows technical depth

---

**Next Step:** See `notes_learning.md` for what we learned in Phase 1.
