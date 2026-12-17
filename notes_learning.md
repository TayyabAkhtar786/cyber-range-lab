# 📚 Learning Notes - Cyber Range Lab

This file tracks what we learn at each phase. Use it to study for interviews, reviews, or just to remember.

---

## Phase 1: Foundation

### What is Wazuh?

**Simple Explanation:**
Imagine a security guard standing at your company's main entrance. Every time someone enters (a log message), the guard checks:
1. Is this person supposed to be here?
2. Are they acting suspicious?
3. Should I raise an alarm?

**Wazuh** is exactly that—a software security guard that reads logs and raises alarms.

### Why Do We Use Wazuh?

✅ **Free** (open-source)
✅ **Lightweight** (runs on 2-4 GB, good for 8GB laptops)
✅ **Used in real companies** (banks, tech, government)
✅ **Industry standard** (SIEM = Security Information & Event Management)
✅ **Easy to learn** (UI is clean, not Splunk's complexity)

### How Does Wazuh Work?

**Flow:**
```
Logs → Wazuh Manager (reads & analyzes) → Wazuh Indexer (stores) → Dashboard (shows alerts)
```

**Example:**
1. Your server generates a log: "Failed login attempt from 192.168.1.100"
2. Wazuh receives it on port 1514 (syslog)
3. Manager checks: "Is this a failed login? Yes!"
4. Manager checks rule: "More than 5 failed logins = suspicious?"
5. If YES → Alert! Dashboard shows red icon
6. You investigate: "Who is 192.168.1.100? Friend or hacker?"

### Docker - What's the Point?

**Without Docker:**
- Install Wazuh manually (20 steps, things break)
- Install Elasticsearch manually (another 10 steps)
- Install Kibana manually
- Manage versions, upgrades, conflicts

**With Docker:**
- One command: `docker-compose up`
- Everything runs in isolated boxes (containers)
- Same setup works on anyone's laptop
- Easy to delete and restart

**Analogy:**
Docker = Shipping containers. Instead of shipping loose boxes that might break, everything is packed in a container. Same container works on any ship, any dock.

### Our 3-Container Setup

| Container | Job | Analogy |
|-----------|-----|---------|
| **Wazuh Manager** | Receives logs, runs detections | Security office (reads reports) |
| **Wazuh Indexer** | Stores logs in database | Filing cabinet (stores records) |
| **Wazuh Dashboard** | Shows alerts visually | Security monitor (TV screen) |

### Key Ports

- **1514** = Manager listens for logs (syslog protocol)
- **9200** = Indexer (database query language)
- **443** = Dashboard (HTTPS web interface)

### What's Next?

Phase 2 will generate fake attack logs and send them to Wazuh. Then you'll see alerts in real-time.

---

## Interview Questions This Answers

**Q: What is SIEM?**
A: Security Information & Event Management. Software that collects logs, detects attacks, and alerts. Wazuh is an open-source SIEM.

**Q: Why use Wazuh over paid tools?**
A: Lightweight, free, same detection logic as expensive tools. Good for learning.

**Q: How do logs reach Wazuh?**
A: Via syslog protocol on port 1514. Servers send logs, Wazuh reads them.

**Q: What does Wazuh Indexer do?**
A: Stores logs in a searchable database. Like Google indexing the internet—fast searches.

---

## Setup Commands Explained

```bash
docker-compose up -d
```
- `-d` = "detached" = run in background (don't hog terminal)
- `up` = start containers
- Equivalent to: Starting Wazuh Manager, Indexer, Dashboard all at once

```bash
docker-compose logs -f wazuh-manager
```
- `logs` = show container output (what it prints)
- `-f` = "follow" = keep showing new logs (like tail -f)
- Useful to see: "Manager started!", errors, warnings

```bash
docker ps
```
- List all running containers
- Shows names, ports, status

---

## Credentials

**Wazuh Dashboard:**
- URL: https://localhost
- Username: `admin`
- Password: `SecurePassword123`

**Wazuh Indexer (backend):**
- URL: https://localhost:9200
- Username: `admin`
- Password: `SecurePassword123`

**⚠️ TO DO:** Change these passwords in `docker-compose.yml` for production.

---

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Connection refused on 443" | Containers still starting, wait 30 sec |
| "Invalid SSL certificate" | Normal (self-signed), click "Proceed" |
| "Containers won't start" | Check: `docker ps -a`, `docker logs <name>` |
| "Out of memory" | Reduce Docker RAM or stop other apps |

---

## Lessons for Your Resume

✅ You understand **SIEM architecture** (Manager, Indexer, Dashboard)
✅ You know **log protocol** (syslog, port 1514)
✅ You can **containerize security tools** (Docker)
✅ You're learning **real security workflow** (not "installed a tool")

---

**Last Updated:** Phase 1 Complete
**Next Phase:** Generate attack logs and send to Wazuh

---

## Phase 2: Python SIEM (Lightweight Alternative)

### Why We Switched From Docker Wazuh to Python SIEM

**Docker Wazuh Issues:**
- Heavy images (required 4+ GB each)
- Registry access problems
- Overkill for learning

**Python SIEM Benefits:**
- ✅ Lightweight (runs on 8GB)
- ✅ You write every line (understand everything)
- ✅ Learn Python (valuable for jobs)
- ✅ Learn network programming (sockets)
- ✅ Learn database design (SQLite)
- ✅ Learn web development (Flask)

### Part 1: Syslog Server

**What is Syslog?**

Syslog is a **standard protocol** for sending log messages across networks.

**Analogy:**
Think of syslog like a postal system:
- **Servers** = People writing letters
- **Syslog** = Standard envelope format
- **Your server** = Post office (receives and files letters)

**Syslog Message Format:**
```
<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100
```

Breaking it down:
| Part | Meaning |
|------|---------|
| `<134>` | Priority (facility=facility_code, severity=code) |
| `Jan 10 15:30:45` | Timestamp |
| `server` | Hostname (which computer sent this) |
| `sshd[1234]` | Service name (sshd=SSH service, 1234=process ID) |
| `Failed password...` | Actual log message |

**Why Port 514?**
- Port 514 is officially reserved for syslog (like port 80 for HTTP)
- UDP protocol (fast, connectionless, good for high-volume logs)

### What Our Code Does

**siem/database.py:**
- Creates SQLite database (file-based, no server needed)
- Table 1: `logs` - stores raw syslog messages
- Table 2: `alerts` - stores detection rule triggers
- Functions to INSERT and SELECT from tables

**siem/syslog_server.py:**
1. Create UDP socket (listen for messages)
2. Bind to 127.0.0.1:10514 (loopback, no special permissions)
3. Receive syslog messages
4. Parse the message (extract timestamp, host, service, message)
5. Store in database
6. Print to console (for debugging)

**Key Python Concepts:**

```python
# Create UDP socket
socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# AF_INET = IPv4 addresses
# SOCK_DGRAM = UDP (Datagram)
# (vs SOCK_STREAM = TCP)

# Bind to listen
socket.bind(("127.0.0.1", 10514))

# Receive messages
data, addr = socket.recvfrom(1024)
# data = the message (up to 1024 bytes)
# addr = (sender_ip, sender_port)
```

### How to Test Part 1

Once you run the server, send a fake log from another terminal:

```bash
# From PowerShell or Bash, send a syslog message
python -c "
import socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.sendto(b'<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100', ('127.0.0.1', 10514))
print('Log sent!')
"
```

The server should print:
```
[+] Log #1: server / sshd
    Message: Failed password for user admin from 192.168.1.100...
```

### Database Design: Why SQLite?

**SQLite advantages:**
- ✅ File-based (no separate database server)
- ✅ Fast for small-to-medium datasets
- ✅ Built into Python (no external install)
- ✅ Perfect for learning

**vs Elasticsearch:**
- ❌ Requires Java + heavy setup
- ❌ Overkill for learning
- ❌ Not beginner-friendly

### Interview Question This Answers

**Q: How do security logs get to the SIEM?**
A: Via syslog protocol (UDP port 514). Servers send structured messages that the SIEM parses, stores, and analyzes.

**Q: What's the difference between UDP and TCP?**
A: TCP = reliable, ordered, slower (HTTP uses this). UDP = fast, connectionless, may lose packets (syslog uses this because speed matters).

**Q: Why not just store logs as text files?**
A: Databases allow fast searching (SELECT WHERE...), filtering, and aggregation. Text files are slow for security analysis.

### What's Next?

Part 2: Detection rules (write Sigma-like rules in Python)
Part 3: Flask dashboard (visualize alerts)
Part 4: Attack log generators (send test logs to your server)

---

## Phase 2: Part 2 - Detection Rules

### What is a Detection Rule?

**Simple definition:**
A detection rule = Pattern + Threshold + Action

**Example:**
```
IF 5+ "Failed password" logs from sshd WITHIN 60 seconds
THEN Alert: SSH_BRUTE_FORCE with severity HIGH
```

**Real-world analogy:**
Like a security guard at a building:
- **Pattern**: "Person trying to enter without badge"
- **Threshold**: "More than 5 times"
- **Action**: "Call police and lock down building"

### The 5 Detection Rules We Built

| Rule | Pattern | Threshold | Severity |
|------|---------|-----------|----------|
| **SSH_BRUTE_FORCE** | Multiple failed SSH logins | 5+ in 60 sec | HIGH |
| **PRIVILEGE_ESCALATION** | Sudo command execution | Any sudo + COMMAND= | MEDIUM |
| **UNAUTHORIZED_ACCESS** | Access denied messages | "denied" + "auth" | MEDIUM |
| **SUSPICIOUS_SERVICE** | Web server as root | httpd running as root | HIGH |
| **MALWARE_SIGNATURE** | Known backdoor commands | nc -l, /bin/bash -i | CRITICAL |

### How Detection Works (Step by Step)

**Step 1: Receive Log**
```
<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100
```

**Step 2: Store in Database**
```
logs table:
  id=1
  timestamp=Jan 10 15:30:45
  host=server
  service=sshd
  message=Failed password for user admin from 192.168.1.100
```

**Step 3: Run Detection Rules**
```python
# Rule: SSH_BRUTE_FORCE
if service == "sshd" and "Failed password" in message:
    count_failures += 1

if count_failures >= 5:
    trigger_alert("SSH_BRUTE_FORCE", "HIGH")
```

**Step 4: Create Alert**
```
alerts table:
  id=1
  rule_name=SSH_BRUTE_FORCE
  severity=HIGH
  message=SSH Brute Force: 5 failed logins for user 'admin'
  timestamp=Jan 10 15:35:00
```

**Step 5: Show to Analyst (You)**
Dashboard shows: 🚨 HIGH | SSH_BRUTE_FORCE | 5 failed logins for user 'admin'

### Why Pattern-Based Detection?

**Signature-based detection** (what we're doing):
- ✅ Fast (simple string matching)
- ✅ No false positives (only matches known patterns)
- ✅ Easy to understand and audit
- ✅ Works in real SOCs (Splunk, Wazuh use this)

**Drawback:**
- ❌ Only catches known attacks (new malware bypasses)

**vs Anomaly-based detection:**
- ✅ Catches unknown attacks
- ❌ Lots of false positives (hard to tune)
- ❌ Requires machine learning

**For this lab: Signature-based is perfect.**

### Rule Code Structure

Each rule is a Python function:

```python
def rule_ssh_brute_force(logs):
    # 1. Count matching logs
    failed_logins = [log for log in logs if "Failed password" in log["message"]]
    
    # 2. Check threshold
    if len(failed_logins) >= 5:
        # 3. Extract context (which user, how many)
        message = f"SSH Brute Force: {len(failed_logins)} failed logins"
        # 4. Return alert
        return ("HIGH", message, failed_logins[-1]["message"])
    
    # No alert
    return None
```

### Real Example: SSH Brute Force

**Attack sequence:**
```
15:30:45 sshd: Failed password for user admin from 192.168.1.100
15:30:50 sshd: Failed password for user admin from 192.168.1.100
15:30:55 sshd: Failed password for user admin from 192.168.1.100
15:31:00 sshd: Failed password for user admin from 192.168.1.100
15:31:05 sshd: Failed password for user admin from 192.168.1.100
15:31:10 sshd: Failed password for user admin from 192.168.1.100  ← ALERT!
```

**Detection:**
```
Count of "Failed password" + "sshd" = 6
Threshold: >= 5
Result: ALERT "SSH_BRUTE_FORCE"
```

### How to Test Rules

```python
# Create a fake log
fake_log = {
    "id": 1,
    "timestamp": "Jan 10 15:30:45",
    "host": "server",
    "service": "sshd",
    "message": "Failed password for user admin from 192.168.1.100"
}

# Run detector
detector = DetectionEngine()
result = detector.rule_ssh_brute_force([fake_log])
print(result)  # None (only 1 log, need 5+)
```

### Interview Question This Answers

**Q: How do detection rules work in a SIEM?**
A: A rule scans logs for patterns (like "Failed password" + "sshd"). When the pattern threshold is met (e.g., 5+ occurrences), it triggers an alert. This is signature-based detection—fast and accurate for known attacks.

**Q: Why not just alert on every failure?**
A: False positives. Users naturally fail passwords sometimes. A threshold (5+) means it's intentional brute force, not user mistakes.

**Q: What's the difference between rules and signatures?**
A: Rules = logic + threshold (e.g., "5+ failures = brute force"). Signatures = exact match (e.g., "netcat command found"). Rules are smarter.

---

## Phase 2: Part 3 - Flask Dashboard

### What is Flask?

**Simple definition:**
Flask is a Python web framework. It turns Python code into a website you can view in a browser.

**Analogy:**
- **Flask** = Restaurant kitchen (prepares food/data)
- **HTML** = Restaurant menu (what you see)
- **Browser** = Dining room (where you eat/view)

**Example:**
```python
@app.route('/dashboard')
def dashboard():
    alerts = get_recent_alerts()  # Get data
    return render_template('dashboard.html', alerts=alerts)  # Show in browser
```

This says: "When user visits /dashboard, run this function, get alerts, and show them in dashboard.html"

### How the Dashboard Works

**Flow:**
```
1. User opens browser
2. Types: http://localhost:5000/dashboard
3. Flask app receives request
4. Calls: get_recent_alerts() from database
5. Passes alerts to HTML template
6. HTML renders: <table with alerts>
7. Browser shows: Pretty dashboard
8. Auto-refresh every 10 seconds (JavaScript)
```

### Dashboard Features

| Feature | What It Shows |
|---------|---------------|
| **Stat Cards** | Total alerts, logs, rules active, status |
| **Recent Alerts** | Last 20 alerts (rule, severity, time) |
| **Alert Stats** | Count of alerts per rule type |
| **Raw Logs** | Last 50 logs received from syslog server |
| **API Endpoints** | JSON data for programmatic access |

### HTML Template (Jinja2)

The dashboard uses **Jinja2 templating** - a way to put Python data into HTML:

```html
<!-- In Python -->
alerts = [
    {'rule_name': 'SSH_BRUTE_FORCE', 'severity': 'HIGH'},
    {'rule_name': 'MALWARE_SIGNATURE', 'severity': 'CRITICAL'},
]

<!-- In HTML Template -->
{% for alert in alerts %}
    <tr>
        <td>{{ alert.rule_name }}</td>
        <td>{{ alert.severity }}</td>
    </tr>
{% endfor %}
```

Output:
```
SSH_BRUTE_FORCE | HIGH
MALWARE_SIGNATURE | CRITICAL
```

### Routes (URL Endpoints)

Flask **routes** = URLs you can visit:

| URL | Purpose |
|-----|---------|
| `http://localhost:5000/` | Home (redirects to /dashboard) |
| `http://localhost:5000/dashboard` | Main dashboard (HTML) |
| `http://localhost:5000/api/alerts` | Get alerts as JSON |
| `http://localhost:5000/api/logs` | Get logs as JSON |
| `http://localhost:5000/api/stats` | Get statistics as JSON |
| `http://localhost:5000/api/health` | Check if system is healthy |

**Why JSON APIs?**
- Dashboard (HTML) = human-readable
- JSON = machine-readable
- APIs allow other tools to read your SIEM data
- Example: Alerting system, automation, mobile apps

### Styling with CSS

The dashboard uses **CSS** for colors and layout:

```css
.severity-critical {
    color: #ff0000;  /* Red for CRITICAL alerts */
    font-weight: bold;
}

.severity-high {
    color: #ff8800;  /* Orange for HIGH alerts */
}
```

**Color meanings:**
- 🔴 RED = CRITICAL (immediate action needed)
- 🟠 ORANGE = HIGH (investigate now)
- 🟡 YELLOW = MEDIUM (monitor)
- 🟢 GREEN = LOW (normal)

### Auto-Refresh (JavaScript)

The HTML has JavaScript that auto-refreshes the dashboard every 10 seconds:

```javascript
// Reload page every 10,000 milliseconds (10 seconds)
setTimeout(function() {
    location.reload();
}, 10000);
```

This means: **You see new alerts appear in real-time** without manually refreshing.

### Interview Question This Answers

**Q: How would you visualize SIEM data for SOC analysts?**
A: Build a web dashboard with Flask (or similar framework). Show alerts in tables, real-time stats, and filter options. Keep it simple - analysts need to see threats quickly.

**Q: What's the difference between rendering HTML and returning JSON?**
A: HTML = rendered in browser (humans see it). JSON = raw data (machines/APIs read it). Same data, different formats.

**Q: Why auto-refresh every 10 seconds?**
A: Analysts need to see alerts as they happen. Waiting is dangerous in security. 10 seconds balances real-time updates with not overwhelming the display.

---

## Phase 2: Part 4 - Attack Log Generators

### Why Generate Fake Attacks?

**Real-world security testing:**
- Can't use real malware (illegal, dangerous)
- Can't attack production systems (would break things)
- Need realistic logs to test detection rules

**Solution: Safe simulation**
- Generate realistic syslog messages
- No actual code execution
- No real attacks
- Perfect for testing

### The 5 Attack Scenarios

#### 1. SSH Attacks
**What attackers do:**
- Brute force passwords (try many passwords fast)
- Try invalid usernames to find valid accounts
- Login from suspicious locations
- Scan for open SSH ports

**Real logs:**
```
Failed password for user admin from 192.168.1.100
Failed password for user admin from 192.168.1.100
Failed password for user admin from 192.168.1.100
```

**What we simulate:**
```python
def brute_force_attack(username="admin", count=6):
    for i in range(count):
        message = "Failed password for user admin from 192.168.1.100"
        send_to_syslog(message)
```

**Detection rule catches it:**
```python
if count_failed_logins >= 5:
    alert("SSH_BRUTE_FORCE", severity="HIGH")
```

#### 2. Privilege Escalation
**What attackers do:**
- Use `sudo` to become root (administrator)
- Access sensitive files (/etc/shadow, database passwords)
- Modify system configuration
- Install persistent backdoors

**Real logs:**
```
user1 : TTY=pts/0 ; USER=root ; COMMAND=cat /etc/shadow
```

**Why it's dangerous:**
- Once attacker is root, they own the entire system
- Can't be removed without full wipe
- Can steal all data

#### 3. Malware/Backdoors
**What attackers do:**
- Install netcat listener (nc -l) for persistent access
- Create reverse shells (bash -i /dev/tcp/...)
- Hide processes (LD_PRELOAD tricks)
- Add cron jobs for auto-startup
- Download malware via curl | bash

**Real logs:**
```
bash[5678]: COMMAND='nc -l -p 4444 -e /bin/sh'
```

**Why it's dangerous:**
- Attacker can connect anytime without credentials
- Completely remote control of system
- Very hard to detect (no authentication)

#### 4. Web Attacks
**What attackers do:**
- SQL Injection (?id=1' OR '1'='1)
- Path Traversal (../../etc/passwd)
- XSS (<script>alert('XSS')</script>)
- Command Injection (; rm -rf /)
- File Upload (upload malicious .php)

**Real logs:**
```
GET /search?id=1' OR '1'='1 HTTP/1.1
```

**Why it's dangerous:**
- Bypass authentication
- Read/modify database
- Execute commands on server
- Steal user data

#### 5. Lateral Movement
**What attackers do:**
- Login from unusual/impossible locations
- Scan network for more servers
- Enumerate services (find vulnerabilities)
- Exfiltrate (steal) data to internet

**Real logs:**
```
Accepted password for admin from 203.0.113.100 [UNUSUAL: First time from this IP]
Port scan detected from 203.0.113.101
```

**Why it's dangerous:**
- Attacker spreads across network
- Compromises multiple systems
- Steals data at scale

### MITRE ATT&CK Framework

Your 5 attacks map to real attacker tactics:

| Attack | MITRE Tactic | Technique |
|--------|--------------|-----------|
| SSH Brute Force | Initial Access | Valid Accounts T1078 |
| Privilege Escalation | Privilege Escalation | Sudo T1548 |
| Malware | Persistence | Cron Job T1053 |
| Web Attack | Initial Access | Exploit T1190 |
| Lateral Movement | Lateral Movement | SSH T1021 |

**Why this matters for jobs:**
- Employers want to know you understand MITRE ATT&CK
- Shows you think like attackers
- Used in real incident response

### How to Read Attack Logs

**SSH Brute Force:**
```
Priority: <134>          (facility=16, severity=6)
Timestamp: Jan 10 15:30:45
Host: server
Service: sshd            ← This is SSH daemon
Message: Failed password for user admin from 192.168.1.100
```

**Key indicators of attack:**
- "Failed password" = wrong password tried
- "from 192.168.1.100" = attacker IP
- Multiple in short time = brute force

**Sudo Escalation:**
```
Priority: <131>          (facility=16, severity=5)
Host: server
Service: sudo
Message: user1 : TTY=pts/0 ; USER=root ; COMMAND=cat /etc/shadow
```

**Key indicators:**
- "sudo" = privilege escalation attempt
- "USER=root" = becoming root
- "COMMAND=cat /etc/shadow" = what they're trying to do

### Testing Detection Rules

**Step 1: Run Attack Simulator**
```bash
python orchestrator.py
```

**Step 2: Watch Dashboard**
Real-time alerts appear as logs arrive

**Step 3: Check Database**
```bash
sqlite3 siem/siem.db "SELECT rule_name, severity, COUNT(*) FROM alerts GROUP BY rule_name;"
```

**Expected Results:**
```
SSH_BRUTE_FORCE | HIGH | 1
PRIVILEGE_ESCALATION | MEDIUM | 1
MALWARE_SIGNATURE | CRITICAL | 2
```

### Interview Question This Answers

**Q: How would you test a SIEM before production deployment?**
A: Generate realistic attack scenarios (SSH brute force, privesc, malware) using log simulators. Verify detection rules trigger correctly. Measure false positive/negative rates.

**Q: What's lateral movement?**
A: After initial compromise, attacker moves across network to other systems. Looks like: unusual IP logins, port scanning, service enumeration, data transfer to internet.

**Q: How do you know if someone's attacking you?**
A: Look for patterns: multiple failed logins (brute force), sudo without reason (privesc), unknown processes (malware), unusual network traffic (exfil).
