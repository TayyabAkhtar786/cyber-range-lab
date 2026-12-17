"""
Web Attack Simulator - Generate logs for web application attacks.

Attack Types:
1. SQL Injection attempts (SQLi)
2. Path Traversal (directory escape)
3. XSS (Cross-Site Scripting)
4. Command Injection
5. File upload exploitation

NO REAL ATTACKS - just HTTP log simulation.
"""

import socket
import random
import time
from datetime import datetime, timedelta


class WebAttackGenerator:
    """Generate web application attack log messages."""

    def __init__(self, server_host="127.0.0.1", server_port=10514):
        self.host = server_host
        self.port = server_port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send_log(self, message):
        """Send a syslog message to the server."""
        try:
            self.sock.sendto(message.encode(), (self.host, self.port))
            print(f"[+] Sent: {message[:80]}...")
        except Exception as e:
            print(f"[ERROR] Failed to send log: {e}")

    def sql_injection_attempt(self, count=3):
        """
        Simulate SQL injection attempts.

        Real example: ?id=1' OR '1'='1
        Attacker trying to bypass authentication or extract data.
        """
        print(f"\n[*] Simulating SQL Injection Attempts: {count}")

        sqli_patterns = [
            "id=1' OR '1'='1",
            "id=1; DROP TABLE users--",
            "id=1' UNION SELECT * FROM passwords--",
            "username=admin' OR 1=1--",
        ]

        for i in range(count):
            pattern = random.choice(sqli_patterns)
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "webserver"
            priority = "<134>"
            attacker_ip = "203.0.113.50"

            message = (
                f"{priority}{timestamp} {hostname} httpd[1234]: "
                f"{attacker_ip} - - [{timestamp}] \"GET /search?{pattern} HTTP/1.1\" "
                f"400 Bad Request"
            )
            self.send_log(message)
            time.sleep(0.5)

    def path_traversal_attempt(self, count=2):
        """
        Simulate path traversal (directory escape) attempts.

        Real example: ../../etc/passwd
        Attacker trying to access files outside web root.
        """
        print(f"\n[*] Simulating Path Traversal Attempts: {count}")

        traversal_patterns = [
            "../../etc/passwd",
            "....//....//....//etc/shadow",
            "../../../windows/system32/config/sam",
            "..%252f..%252fetc%252fpasswd",
        ]

        for i in range(count):
            pattern = random.choice(traversal_patterns)
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "webserver"
            priority = "<134>"
            attacker_ip = "203.0.113.51"

            message = (
                f"{priority}{timestamp} {hostname} httpd[1234]: "
                f"{attacker_ip} - - [{timestamp}] \"GET /{pattern} HTTP/1.1\" "
                f"403 Forbidden"
            )
            self.send_log(message)
            time.sleep(0.5)

    def xss_attempt(self):
        """
        Simulate Cross-Site Scripting (XSS) attempt.

        Real example: <script>alert('XSS')</script>
        Attacker trying to inject JavaScript into web application.
        """
        print("\n[*] Simulating XSS Attempt")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "webserver"
        priority = "<134>"
        attacker_ip = "203.0.113.52"

        xss_payload = "<script>alert('XSS')</script>"

        message = (
            f"{priority}{timestamp} {hostname} httpd[1234]: "
            f"{attacker_ip} - - [{timestamp}] \"POST /comment HTTP/1.1\" "
            f"Payload: {xss_payload}"
        )
        self.send_log(message)

    def command_injection(self):
        """
        Simulate command injection attempt.

        Real example: ; rm -rf /
        Attacker trying to execute OS commands through web app.
        """
        print("\n[*] Simulating Command Injection")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "webserver"
        priority = "<134>"
        attacker_ip = "203.0.113.53"

        message = (
            f"{priority}{timestamp} {hostname} httpd[1234]: "
            f"{attacker_ip} - - [{timestamp}] \"GET /ping?host=8.8.8.8;cat /etc/passwd HTTP/1.1\" "
            f"400 Bad Request - Command Injection Detected"
        )
        self.send_log(message)

    def file_upload_exploitation(self):
        """
        Simulate file upload exploitation.

        Real technique: Upload malicious .php/.jsp file to get RCE.
        """
        print("\n[*] Simulating File Upload Exploitation")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "webserver"
        priority = "<134>"
        attacker_ip = "203.0.113.54"

        message = (
            f"{priority}{timestamp} {hostname} httpd[1234]: "
            f"{attacker_ip} - - [{timestamp}] \"POST /upload HTTP/1.1\" "
            f"File upload detected: shell.php (suspicious extension)"
        )
        self.send_log(message)


def run_web_attack_simulation():
    """Run all web attack scenarios."""
    print("\n" + "="*60)
    print("WEB ATTACK SIMULATION")
    print("="*60)

    generator = WebAttackGenerator()

    # Attack 1: SQL Injection
    generator.sql_injection_attempt(count=3)
    time.sleep(2)

    # Attack 2: Path Traversal
    generator.path_traversal_attempt(count=2)
    time.sleep(2)

    # Attack 3: XSS
    generator.xss_attempt()
    time.sleep(2)

    # Attack 4: Command Injection
    generator.command_injection()
    time.sleep(2)

    # Attack 5: File Upload
    generator.file_upload_exploitation()

    print("\n[✓] Web attack simulation complete")


if __name__ == "__main__":
    run_web_attack_simulation()
