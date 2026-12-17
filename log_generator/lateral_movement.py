"""
Lateral Movement Simulator - Generate logs for attacker movement within network.

Attack Types:
1. SSH from unusual IP (compromised account used from new location)
2. Port scanning detected
3. Service enumeration
4. Network reconnaissance
5. Data exfiltration attempts

NO REAL ATTACKS - just log simulation.
"""

import socket
import random
import time
from datetime import datetime, timedelta


class LateralMovementGenerator:
    """Generate lateral movement attack log messages."""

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

    def ssh_unusual_location(self, count=2):
        """
        Simulate SSH logins from unusual/impossible locations.

        Real scenario:
        - User normally logs in from USA
        - Suddenly logs in from China 2 minutes later
        - Indicates: account compromise or VPN usage
        """
        print(f"\n[*] Simulating SSH from Unusual Location: {count} logins")

        unusual_ips = ["203.0.113.100", "198.51.100.50", "192.0.2.200"]
        username = "admin"

        for i in range(count):
            ip = random.choice(unusual_ips)
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "server"
            priority = "<132>"  # Auth success

            message = (
                f"{priority}{timestamp} {hostname} sshd[2456]: "
                f"Accepted password for {username} from {ip} port 22 ssh2 "
                f"[UNUSUAL: First time logging in from this IP]"
            )
            self.send_log(message)
            time.sleep(0.5)

    def port_scanning(self):
        """
        Simulate network port scanning detection.

        Real tool: nmap, masscan, etc.
        Attacker trying to find open ports/services on network.
        """
        print("\n[*] Simulating Port Scanning Detection")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "firewall"
        priority = "<133>"
        attacker_ip = "203.0.113.101"

        message = (
            f"{priority}{timestamp} {hostname} iptables: "
            f"Port scan detected from {attacker_ip}: "
            f"SYN packets to ports 22,80,443,3306,5432,8080 in 10 seconds"
        )
        self.send_log(message)

    def service_enumeration(self, count=3):
        """
        Simulate service enumeration (banner grabbing).

        Real technique: Connect to services and read version info
        to find vulnerabilities.
        """
        print(f"\n[*] Simulating Service Enumeration: {count} attempts")

        services = [
            ("SSH", "22"),
            ("HTTP", "80"),
            ("HTTPS", "443"),
            ("MySQL", "3306"),
            ("PostgreSQL", "5432"),
        ]

        for i in range(count):
            service, port = random.choice(services)
            timestamp = (datetime.now() - timedelta(seconds=count - i)).strftime("%b %d %H:%M:%S")
            hostname = "ids"
            priority = "<134>"
            attacker_ip = "203.0.113.102"

            message = (
                f"{priority}{timestamp} {hostname} snort: "
                f"Service enumeration detected: {service} banner grab from {attacker_ip} port {port}"
            )
            self.send_log(message)
            time.sleep(0.5)

    def network_reconnaissance(self):
        """
        Simulate network reconnaissance (ARP scanning, DNS queries).

        Real technique: attacker mapping network topology
        to find target servers.
        """
        print("\n[*] Simulating Network Reconnaissance")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "dns"
        priority = "<133>"
        attacker_ip = "203.0.113.103"

        message = (
            f"{priority}{timestamp} {hostname} dnsmasq: "
            f"Reconnaissance: Rapid DNS lookups from {attacker_ip} "
            f"for internal servers (db01, db02, app01, app02)"
        )
        self.send_log(message)

    def data_exfiltration_attempt(self):
        """
        Simulate data exfiltration (attacker stealing data).

        Real indicators:
        - Unusual outbound connections
        - Large data transfers
        - Connection to suspicious external IPs
        """
        print("\n[*] Simulating Data Exfiltration Attempt")

        timestamp = datetime.now().strftime("%b %d %H:%M:%S")
        hostname = "firewall"
        priority = "<133>"
        internal_ip = "10.0.1.50"
        external_ip = "203.0.113.104"

        message = (
            f"{priority}{timestamp} {hostname} fw_rules: "
            f"Suspicious outbound: {internal_ip} -> {external_ip}:443 "
            f"Large data transfer (2.5 GB) detected - Possible exfiltration"
        )
        self.send_log(message)


def run_lateral_movement_simulation():
    """Run all lateral movement attack scenarios."""
    print("\n" + "="*60)
    print("LATERAL MOVEMENT ATTACK SIMULATION")
    print("="*60)

    generator = LateralMovementGenerator()

    # Attack 1: SSH from unusual location
    generator.ssh_unusual_location(count=2)
    time.sleep(2)

    # Attack 2: Port scanning
    generator.port_scanning()
    time.sleep(2)

    # Attack 3: Service enumeration
    generator.service_enumeration(count=3)
    time.sleep(2)

    # Attack 4: Network reconnaissance
    generator.network_reconnaissance()
    time.sleep(2)

    # Attack 5: Data exfiltration
    generator.data_exfiltration_attempt()

    print("\n[✓] Lateral movement attack simulation complete")


if __name__ == "__main__":
    run_lateral_movement_simulation()
