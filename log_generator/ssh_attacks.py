"""
SSH Attack Simulator - Generate syslog messages for SSH-based attacks.

Attack Types:
1. Brute force login attempts (multiple failed passwords)
2. Invalid username attempts
3. Successful logins from suspicious IPs
4. SSH connection refused
5. Key exchange failures

NO REAL ATTACKS - just log text simulation.
"""

import socket
import random
import time
from datetime import datetime, timedelta


class SSHAttackGenerator:
    """Generate SSH attack log messages."""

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

    def brute_force_attack(self, username="admin", count=6):
        """
        Simulate SSH brute force attack.
        Multiple failed login attempts in quick succession.
        """
        print(f"\n[*] Simulating SSH Brute Force: {count} attempts for user '{username}'")

        suspicious_ips = ["192.168.1.100", "192.168.1.101", "10.0.0.50", "203.0.113.45"]
        attacker_ip = random.choice(suspicious_ips)

        for i in range(count):
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "server"
            priority = "<134>"  # Facility: security/auth, Severity: warning

            message = (
                f"{priority}{timestamp} {hostname} sshd[1234]: "
                f"Failed password for user {username} from {attacker_ip} port 22 ssh2"
            )
            self.send_log(message)
            time.sleep(0.5)  # Small delay between attempts

    def invalid_username_attempt(self, count=3):
        """
        Simulate attempts with invalid usernames.
        Often used to find valid accounts.
        """
        print(f"\n[*] Simulating Invalid Username Attempts: {count} attempts")

        invalid_usernames = ["admin1", "root2", "test123", "admin_", "user_backup"]
        attacker_ip = "192.168.1.105"

        for i in range(count):
            username = random.choice(invalid_usernames)
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "server"
            priority = "<134>"

            message = (
                f"{priority}{timestamp} {hostname} sshd[1234]: "
                f"Invalid user {username} from {attacker_ip} port 22"
            )
            self.send_log(message)
            time.sleep(0.5)

    def successful_login_suspicious_ip(self):
        """
        Simulate successful login from unusual/suspicious IP.
        Often indicates compromised account or attacker.
        """
        print("\n[*] Simulating Successful Login from Suspicious IP")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "server"
        priority = "<132>"  # Auth success
        suspicious_ip = "203.0.113.45"  # Unusual IP
        username = "admin"

        message = (
            f"{priority}{timestamp} {hostname} sshd[2456]: "
            f"Accepted password for {username} from {suspicious_ip} port 22 ssh2"
        )
        self.send_log(message)

    def connection_refused(self, count=2):
        """
        Simulate SSH connection refused (port not open, service down, etc).
        Can indicate scanning/reconnaissance.
        """
        print(f"\n[*] Simulating SSH Connection Refused: {count} attempts")

        attacker_ip = "192.168.1.110"

        for i in range(count):
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "server"
            priority = "<133>"  # Auth error

            message = (
                f"{priority}{timestamp} {hostname} sshd[1234]: "
                f"Connection closed by authenticating user admin {attacker_ip} port 22"
            )
            self.send_log(message)
            time.sleep(1)

    def key_exchange_failure(self):
        """
        Simulate SSH key exchange failure (bad cipher, version mismatch, etc).
        Can indicate scanning or old/broken tools.
        """
        print("\n[*] Simulating SSH Key Exchange Failure")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "server"
        priority = "<134>"
        attacker_ip = "192.168.1.115"

        message = (
            f"{priority}{timestamp} {hostname} sshd[1234]: "
            f"error: Unable to negotiate with {attacker_ip} port 22: no matching key exchange method found"
        )
        self.send_log(message)


def run_ssh_attack_simulation():
    """Run all SSH attack scenarios."""
    print("\n" + "="*60)
    print("SSH ATTACK SIMULATION")
    print("="*60)

    generator = SSHAttackGenerator()

    # Attack 1: Brute force
    generator.brute_force_attack(username="admin", count=6)
    time.sleep(2)

    # Attack 2: Invalid usernames
    generator.invalid_username_attempt(count=3)
    time.sleep(2)

    # Attack 3: Successful login from suspicious IP
    generator.successful_login_suspicious_ip()
    time.sleep(2)

    # Attack 4: Connection refused
    generator.connection_refused(count=2)
    time.sleep(2)

    # Attack 5: Key exchange failure
    generator.key_exchange_failure()

    print("\n[✓] SSH attack simulation complete")


if __name__ == "__main__":
    run_ssh_attack_simulation()
