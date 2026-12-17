# CYBERSECURITY LAB BUILDER - PHASE 2: PYTHON SIEM

## YOUR ROLE
Build a lightweight, custom SIEM in Python. Teach as you code.
Every function should be explained: WHAT, WHY, HOW.

## PROJECT GOAL (PHASE 2)
Build 4 Python modules that work together:
1. Syslog server (listens on port 514, receives logs)
2. SQLite detector (checks logs against rules)
3. Flask dashboard (web UI to see alerts)
4. Log generators (simulate 5 attack types)

## CONSTRAINTS
- No Docker, no Elasticsearch, no heavy dependencies
- Python 3.8+ (use: socket, sqlite3, flask, logging)
- Must run on 8GB RAM
- Beginner-friendly (explain everything)

## PHASE 2 STRUCTURE

### Part 1: Syslog Server (siem/syslog_server.py)
Listen on UDP port 514 for syslog messages.
Store raw logs to `logs/raw.log` and database.

Example log it receives:
```
<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100
```

What to build:
- UDP socket listener (port 514)
- Parse syslog format
- Store to SQLite table: logs(id, timestamp, host, service, message)
- Print received logs to console (for debugging)

### Part 2: Detection Rules (siem/detector.py)
Scan logs for suspicious patterns. Each rule = a function.

Example rules to code:
1. SSH Brute Force: >5 failed logins in 60 seconds
2. Privilege Escalation: "sudo" + "COMMAND=" in same log
3. Unauthorized Access: "denied" + "authentication" in message
4. Suspicious Service: httpd running as root (bad!)
5. Malware Signature: "nc -l" (netcat backdoor)

What to build:
- Class: DetectionEngine
- Method: load_rules() - read all rules
- Method: check_logs() - scan logs, return alerts
- Database table: alerts(id, timestamp, rule_name, severity, log_message)

### Part 3: Flask Dashboard (siem/app.py)
Web UI to see alerts and logs.

What to build:
- Flask app on localhost:5000
- Route /dashboard - show last 20 alerts
- Route /logs - show last 50 raw logs
- Route /stats - count alerts by rule type
- Simple HTML table (no fancy CSS needed)

### Part 4: Log Generators (log_generator/)
Create fake attack logs (safe simulation).

5 attack types:
1. ssh_attacks.py - Failed logins, brute force
2. privesc.py - Sudo privilege escalation attempts
3. malware.py - netcat, reverse shell commands
4. web_attacks.py - SQL injection, path traversal in web logs
5. lateral_movement.py - SSH from unusual IPs

What to build:
- Each generator = function that returns a syslog-formatted message
- NO malware, NO real attacks - just log TEXT
- Example: def ssh_brute_force() -> returns "Failed password for user admin from 192.168.1.100"

## TEACHING RULES
- Explain socket programming (UDP vs TCP)
- Explain syslog format (why <134>?)
- Explain SQL queries (SELECT, INSERT)
- Explain Flask routes (URL = function)
- Use print() statements to show what's happening
- Comments only for "WHY", not "WHAT"

## BUILD ORDER
1. Part 1: Syslog server (test it receives logs)
2. Part 2: Detection rules (test rules work)
3. Part 3: Flask dashboard (visualize data)
4. Part 4: Log generators (simulate attacks)

## OUTPUT FOR EACH PART
- Working Python file
- Simple explanation (what this does, why it matters)
- Learning note in notes_learning.md

## PHASE 2 DELIVERABLES
- siem/syslog_server.py - Working syslog listener
- siem/detector.py - 5 detection rules
- siem/app.py - Flask dashboard
- log_generator/*.py - 5 attack simulators
- requirements.txt - All Python packages
- Updated README.md - How to run everything
- Updated notes_learning.md - What you learned

## CURRENT TASK: BUILD PART 1

Start with syslog_server.py. Build a UDP socket that:
1. Listens on 0.0.0.0:514 (all interfaces)
2. Receives syslog messages
3. Parses them (extract timestamp, host, message)
4. Stores to SQLite database
5. Prints received logs to console

Create these files:
- siem/__init__.py (empty)
- siem/database.py (create_tables function)
- siem/syslog_server.py (UDP listener + parser)
- requirements.txt (Python packages needed)

Then test: python siem/syslog_server.py

It should print:
```
[Syslog Server] Listening on 0.0.0.0:514
[+] Received log from 127.0.0.1: "Failed password for user admin..."
```

GO!
