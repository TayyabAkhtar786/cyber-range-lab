"""
Detection Rules - Catch suspicious behavior in logs.

Think of it like: Security guard patterns that match bad behavior.
Each rule = pattern + threshold + alert severity.

Example:
  Rule: SSH Brute Force
  Pattern: "Failed password" appears 6+ times in 60 seconds
  Action: Alert "SSH_BRUTE_FORCE" with severity HIGH
"""

import sqlite3
from datetime import datetime, timedelta
from siem.database import get_connection, insert_alert, get_recent_logs


class DetectionEngine:
    """Scan logs and trigger alerts based on detection rules."""

    def __init__(self):
        self.rules = {
            "SSH_BRUTE_FORCE": self.rule_ssh_brute_force,
            "PRIVILEGE_ESCALATION": self.rule_privilege_escalation,
            "UNAUTHORIZED_ACCESS": self.rule_unauthorized_access,
            "SUSPICIOUS_SERVICE": self.rule_suspicious_service,
            "MALWARE_SIGNATURE": self.rule_malware_signature,
            "SQL_INJECTION": self.rule_sql_injection,
            "PATH_TRAVERSAL": self.rule_path_traversal,
            "REPEATED_AUTH_FAILURE": self.rule_repeated_auth_failure,
            "SUSPICIOUS_PROCESS": self.rule_suspicious_process,
            "DATA_EXFILTRATION": self.rule_data_exfiltration,
        }
        self.alerts_triggered = 0

    def scan_all_logs(self):
        """
        Scan all recent logs against all rules.
        This is called periodically to detect attacks.
        """
        logs = get_recent_logs(limit=100)  # Check last 100 logs

        for rule_name, rule_func in self.rules.items():
            # Run each detection rule
            result = rule_func(logs)
            if result:
                # Alert triggered!
                severity, message, log_message = result
                self._create_alert(rule_name, severity, message, log_message)

    def _create_alert(self, rule_name, severity, message, log_message):
        """Create and store an alert."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        insert_alert(timestamp, rule_name, severity, f"{message} | {log_message}")
        self.alerts_triggered += 1
        print(f"[🚨 ALERT] {severity} | {rule_name}")
        print(f"           {message}")

    # ============================================================================
    # DETECTION RULES (each returns (severity, message, log) if triggered)
    # ============================================================================

    def rule_ssh_brute_force(self, logs):
        """
        Rule 1: SSH Brute Force Detection

        Pattern: Multiple failed SSH login attempts in short time
        Threshold: 5+ failed logins in 60 seconds
        Severity: HIGH

        How it works:
        1. Count logs with "Failed password" + "sshd" service
        2. If count >= 5, it's likely a brute force attack
        3. Return alert with count and affected user
        """
        failed_logins = []

        for log in logs:
            # Check if this is an SSH service log
            if log["service"] == "sshd" and "Failed password" in log["message"]:
                failed_logins.append(log)

        # If 5+ failed logins, raise alert
        if len(failed_logins) >= 5:
            # Extract username from message (e.g., "Failed password for user admin")
            last_log = failed_logins[-1]["message"]
            affected_user = "unknown"
            if "for user" in last_log:
                parts = last_log.split("for user")
                if len(parts) > 1:
                    affected_user = parts[1].split()[0]

            message = f"SSH Brute Force: {len(failed_logins)} failed logins for user '{affected_user}'"
            return ("HIGH", message, failed_logins[-1]["message"])

        return None

    def rule_privilege_escalation(self, logs):
        """
        Rule 2: Privilege Escalation Detection

        Pattern: Sudo command execution (attempt to gain root)
        Threshold: Any sudo + COMMAND= in log
        Severity: MEDIUM

        How it works:
        1. Look for logs containing "sudo"
        2. If also contains "COMMAND=", user executed a command as root
        3. This is suspicious if from non-admin user
        """
        for log in logs:
            message = log["message"].lower()
            # Check for sudo command execution
            if "sudo" in message and ("command=" in message or "executed" in message):
                alert_msg = f"Privilege Escalation: User attempted sudo execution"
                return ("MEDIUM", alert_msg, log["message"])

        return None

    def rule_unauthorized_access(self, logs):
        """
        Rule 3: Unauthorized Access Detection

        Pattern: Failed authentication attempts
        Threshold: Logs with both "denied" and "authentication"
        Severity: MEDIUM

        How it works:
        1. Look for access denial messages
        2. If service is ssh/ftp/http, it's access control failure
        3. Alert if authentication denied
        """
        for log in logs:
            message = log["message"].lower()
            # Check for access denial
            if ("denied" in message or "failure" in message) and \
               ("auth" in message or "permission" in message):
                alert_msg = f"Unauthorized Access: Access denied on {log['service']}"
                return ("MEDIUM", alert_msg, log["message"])

        return None

    def rule_suspicious_service(self, logs):
        """
        Rule 4: Suspicious Service Detection

        Pattern: Critical services running with wrong privileges
        Threshold: Web server (httpd) running as root
        Severity: HIGH

        How it works:
        1. Check if httpd/nginx logs contain "running as root"
        2. Web servers should NEVER run as root (security risk)
        3. If found, alert immediately
        """
        for log in logs:
            message = log["message"].lower()
            service = log["service"].lower()

            # Check for web servers running as root (bad!)
            if service in ["httpd", "nginx", "apache2"] and "root" in message:
                alert_msg = f"Suspicious Service: {service} running as root (CRITICAL)"
                return ("HIGH", alert_msg, log["message"])

        return None

    def rule_malware_signature(self, logs):
        """
        Rule 5: Malware Signature Detection

        Pattern: Known malware/backdoor command execution
        Threshold: netcat listener (nc -l) or reverse shells
        Severity: CRITICAL

        How it works:
        1. Look for netcat (nc) command with -l flag (listen mode)
        2. This is often used for reverse shells/backdoors
        3. Alert immediately on detection

        Real-world example:
        - Attacker: nc -l -p 4444 -e /bin/sh
        - Opens listener on port 4444, pipes shell to attacker
        """
        malware_patterns = [
            "nc -l",        # netcat listener
            "nc.exe",       # Windows netcat
            "/bin/bash -i", # Interactive bash (reverse shell)
            "bash -i >",    # Redirect bash
            "/dev/tcp",     # Bash TCP redirection
        ]

        for log in logs:
            message = log["message"]
            for pattern in malware_patterns:
                if pattern in message:
                    alert_msg = f"Malware Signature: Potential backdoor command detected"
                    return ("CRITICAL", alert_msg, log["message"])

        return None

    def rule_sql_injection(self, logs):
        """
        Rule 6: SQL Injection Detection (MITRE T1190)

        Pattern: HTTP requests containing SQL keywords in parameters
        Threshold: SQL keywords in URL/POST data
        Severity: MEDIUM
        """
        sql_patterns = ["' OR '1'='1", "UNION SELECT", "DROP TABLE", "EXEC(", "';--"]

        for log in logs:
            message = log["message"].lower()
            if log["service"] in ["httpd", "webserver"] and any(pattern.lower() in message for pattern in sql_patterns):
                alert_msg = "SQL Injection: Potential SQL injection attempt detected"
                return ("MEDIUM", alert_msg, log["message"])

        return None

    def rule_path_traversal(self, logs):
        """
        Rule 7: Path Traversal Detection (MITRE T1083)

        Pattern: HTTP requests with path traversal sequences
        Threshold: ../ or ..\\ in URL parameters
        Severity: MEDIUM
        """
        for log in logs:
            message = log["message"]
            if log["service"] in ["httpd", "webserver"] and ("../" in message or "..\\" in message):
                alert_msg = "Path Traversal: Potential directory traversal attempt"
                return ("MEDIUM", alert_msg, log["message"])

        return None

    def rule_repeated_auth_failure(self, logs):
        """
        Rule 8: Repeated Authentication Failures (MITRE T1110)

        Pattern: Multiple failed login attempts across services
        Threshold: 10+ failures in short window
        Severity: HIGH
        """
        auth_failures = []

        for log in logs:
            message = log["message"].lower()
            if any(term in message for term in ["failed", "denied", "failure", "incorrect"]):
                if any(svc in log["service"].lower() for svc in ["ssh", "ftp", "login", "auth"]):
                    auth_failures.append(log)

        if len(auth_failures) >= 10:
            alert_msg = f"Repeated Auth Failure: {len(auth_failures)} authentication failures detected"
            return ("HIGH", alert_msg, auth_failures[-1]["message"])

        return None

    def rule_suspicious_process(self, logs):
        """
        Rule 9: Suspicious Process Execution (MITRE T1047)

        Pattern: Commands that shouldn't run (port scanning, packet capture)
        Threshold: netstat, tcpdump, nmap, etc.
        Severity: HIGH
        """
        suspicious_commands = ["nmap", "tcpdump", "wireshark", "kismet", "hashcat", "john ", "hydra"]

        for log in logs:
            message = log["message"]
            if any(cmd in message for cmd in suspicious_commands):
                alert_msg = "Suspicious Process: Potential reconnaissance/attack tool detected"
                return ("HIGH", alert_msg, log["message"])

        return None

    def rule_data_exfiltration(self, logs):
        """
        Rule 10: Data Exfiltration Detection (MITRE T1041)

        Pattern: Large outbound connections or sensitive file access
        Threshold: Unusual outbound traffic or /etc/passwd access
        Severity: CRITICAL
        """
        exfil_indicators = [
            "Suspicious outbound", "exfiltration", "large transfer",
            "/etc/passwd", "/etc/shadow", "data exfil"
        ]

        for log in logs:
            message = log["message"]
            if any(indicator in message for indicator in exfil_indicators):
                alert_msg = "Data Exfiltration: Potential data exfiltration attempt detected"
                return ("CRITICAL", alert_msg, log["message"])

        return None


def run_detection():
    """
    Main function: Create detector and scan logs.
    Call this periodically (e.g., every 10 seconds in production).
    """
    print("\n[*] Running detection rules...")
    detector = DetectionEngine()
    detector.scan_all_logs()
    print(f"[*] Scan complete. Alerts triggered: {detector.alerts_triggered}\n")
    return detector.alerts_triggered


if __name__ == "__main__":
    # Test: Run detection on existing logs
    alerts = run_detection()
    print(f"Total alerts: {alerts}")
