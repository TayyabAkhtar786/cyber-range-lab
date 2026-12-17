# 🛡️ Cyber Range Lab - Local Security Detection Lab

A free, reproducible security lab on your laptop. Simulate cyber attacks, write detection rules, and learn how real SOCs (Security Operations Centers) work.

## What Is This?

**Think of it like a security gym:**
- **Wazuh** = Security guard reading logs
- **Docker** = Isolated environments (attacks stay contained)
- **Detection Rules** = Patterns that catch bad behavior

You'll:
1. Generate fake attack logs (safe, no malware)
2. Send them to Wazuh
3. Write rules to detect them
4. See alerts on the dashboard

## 🚀 Quick Start

### Prerequisites
- **WSL2** on Windows (or native Linux)
- **Docker** (install from docker.com)
- **8GB+ RAM** available
- **Git** (for version control)

### Run the Lab

```bash
# 1. Navigate to lab
cd cyber-range-lab

# 2. Start containers (first time takes ~2 min)
docker-compose up -d

# 3. Wait for Wazuh to initialize (check logs)
docker-compose logs -f wazuh-manager

# 4. Open Wazuh dashboard
# URL: https://localhost
# Username: admin
# Password: SecurePassword123 (change this later!)
```

### Send Test Logs

```bash
# Generate fake malicious logs
python3 python_scripts/generate_logs.py

# Send to Wazuh
# Logs are written to ./logs/ and Wazuh reads them
```

## 📁 Project Structure

```
cyber-range-lab/
├── docker-compose.yml      # Wazuh + indexer + dashboard config
├── logs/                   # Fake attack logs generated here
├── python_scripts/         # Scripts to generate attack simulations
├── wazuh_config/           # Custom Wazuh rules & configs
├── notes_learning.md       # Learning notes (what we learned)
├── README.md              # This file
└── .claude/               # Claude Code instructions
```

## 🎯 Lab Components

| Component | Role | Port |
|-----------|------|------|
| **Wazuh Manager** | Receives & analyzes logs | 1514 (syslog) |
| **Wazuh Indexer** | Stores logs (like database) | 9200 |
| **Wazuh Dashboard** | Web UI to see alerts | 443 (HTTPS) |

## 📚 Learning Path (Phase by Phase)

### Phase 1: Foundation ✅
- [x] Docker Compose setup
- [x] Wazuh containers running
- [ ] Generate fake logs

### Phase 2: Log Generation
- [ ] Create Python script to simulate attack logs
- [ ] Send to Wazuh
- [ ] See logs in dashboard

### Phase 3: Detection Rules
- [ ] Write Sigma rules (what to detect)
- [ ] Map to MITRE ATT&CK framework
- [ ] Test rule accuracy (true/false positives)

### Phase 4: Real Detection
- [ ] 10 production-ready detection rules
- [ ] Validation report
- [ ] GitHub documentation

## 🔐 Security Notes

- **Passwords**: Change default credentials in `docker-compose.yml`
- **Network**: Only expose to localhost (not internet-facing)
- **Logs**: Fake only—no real attacks or malware

## 🐛 Troubleshooting

### Containers won't start
```bash
# Check Docker is running
docker ps

# View logs
docker-compose logs

# Restart
docker-compose restart
```

### Can't access dashboard
- Wait 30 seconds for startup
- Check HTTPS: `https://localhost` (not http)
- Verify credentials (admin / SecurePassword123)

### Out of memory
- Increase Docker memory (Settings > Resources)
- Reduce replicas in docker-compose.yml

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
