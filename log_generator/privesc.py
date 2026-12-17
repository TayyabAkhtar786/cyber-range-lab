"""
Privilege Escalation Attack Simulator - Generate sudo/privilege escalation logs.

Attack Types:
1. Sudo command execution (user becomes root)
2. Failed sudo attempts (user tried to escalate but failed)
3. Sudoers file modification attempts
4. Sudo without password (misconfiguration)
5. Sudo permission denied

NO REAL ESCALATION - just log text simulation.
"""

import socket
import random
import time
from datetime import datetime, timedelta


class PrivescAttackGenerator:
    """Generate privilege escalation attack log messages."""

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

    def sudo_command_execution(self, command="cat /etc/shadow", username="user1", count=1):
        """
        Simulate successful sudo command execution.
        User ran a command with elevated privileges.

        Real example: sudo cat /etc/shadow (attacker reading password hashes)
        """
        print(f"\n[*] Simulating Sudo Command Execution: {count} command(s)")

        dangerous_commands = [
            "cat /etc/shadow",
            "cat /etc/passwd",
            "visudo",
            "id",
            "whoami",
            "chmod 777 /etc/passwd",
            "useradd attacker",
        ]

        for i in range(count):
            cmd = random.choice(dangerous_commands) if command == "cat /etc/shadow" else command
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "server"
            priority = "<131>"  # Auth notice (high priority)

            message = (
                f"{priority}{timestamp} {hostname} sudo: {username} : "
                f"TTY=pts/0 ; PWD=/home/{username} ; USER=root ; COMMAND={cmd}"
            )
            self.send_log(message)
            time.sleep(0.5)

    def failed_sudo_attempt(self, count=3):
        """
        Simulate failed sudo attempts (incorrect password).
        Could indicate unauthorized user trying to escalate.
        """
        print(f"\n[*] Simulating Failed Sudo Attempts: {count} attempts")

        usernames = ["user1", "user2", "attacker", "guest"]
        username = random.choice(usernames)

        for i in range(count):
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "server"
            priority = "<133>"  # Auth error

            message = (
                f"{priority}{timestamp} {hostname} sudo: {username} : "
                f"3 incorrect password attempts ; TTY=pts/0 ; PWD=/home/{username} ; USER=root"
            )
            self.send_log(message)
            time.sleep(0.5)

    def sudoers_modification_attempt(self):
        """
        Simulate attempt to modify sudoers file.
        Attacker trying to give themselves permanent root access.
        """
        print("\n[*] Simulating Sudoers File Modification Attempt")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "server"
        priority = "<131>"
        username = "attacker"

        message = (
            f"{priority}{timestamp} {hostname} sudo: {username} : "
            f"TTY=pts/0 ; PWD=/home/{username} ; USER=root ; COMMAND=/bin/nano /etc/sudoers"
        )
        self.send_log(message)

    def sudo_without_password(self):
        """
        Simulate sudo command executed without password.
        Indicates misconfiguration (NOPASSWD in sudoers).
        High risk - attackers exploit this.
        """
        print("\n[*] Simulating Sudo Without Password (Misconfiguration)")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "server"
        priority = "<131>"
        username = "www-data"

        message = (
            f"{priority}{timestamp} {hostname} sudo: {username} : "
            f"TTY=unknown ; PWD=/ ; USER=root ; COMMAND=/usr/bin/systemctl restart apache2 ; "
            f"(no password required)"
        )
        self.send_log(message)

    def permission_denied(self, count=2):
        """
        Simulate sudo permission denied (user not in sudoers).
        Could indicate:
        1. User trying to do something they shouldn't
        2. Normal user attempting escalation (potential threat)
        """
        print(f"\n[*] Simulating Sudo Permission Denied: {count} attempts")

        usernames = ["guest", "visitor", "attacker"]

        for i in range(count):
            username = random.choice(usernames)
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "server"
            priority = "<133>"

            message = (
                f"{priority}{timestamp} {hostname} sudo: {username} : "
                f"user NOT in sudoers ; TTY=pts/0 ; PWD=/ ; USER=root"
            )
            self.send_log(message)
            time.sleep(0.5)


def run_privesc_attack_simulation():
    """Run all privilege escalation attack scenarios."""
    print("\n" + "="*60)
    print("PRIVILEGE ESCALATION ATTACK SIMULATION")
    print("="*60)

    generator = PrivescAttackGenerator()

    # Attack 1: Sudo command execution (dangerous)
    generator.sudo_command_execution(username="user1", count=3)
    time.sleep(2)

    # Attack 2: Failed sudo attempts
    generator.failed_sudo_attempt(count=3)
    time.sleep(2)

    # Attack 3: Sudoers modification
    generator.sudoers_modification_attempt()
    time.sleep(2)

    # Attack 4: Sudo without password
    generator.sudo_without_password()
    time.sleep(2)

    # Attack 5: Permission denied
    generator.permission_denied(count=2)

    print("\n[✓] Privilege escalation attack simulation complete")


if __name__ == "__main__":
    run_privesc_attack_simulation()
