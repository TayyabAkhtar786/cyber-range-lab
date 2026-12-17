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
