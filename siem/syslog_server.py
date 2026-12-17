"""
Syslog Server - Receives and parses security logs.

Think of it like: A postal worker opening envelopes and filing letters by type.
Servers send syslog messages (like letters), we receive and store them.

Syslog Format:
<134>Jan 10 15:30:45 server sshd[1234]: Failed password for user admin from 192.168.1.100

<134> = Priority (facility + severity)
Jan 10 15:30:45 = Timestamp
server = Hostname
sshd[1234] = Service (application name)
Failed password... = Message
"""

import socket
import threading
import time
from datetime import datetime
from siem.database import create_tables, insert_log


class SyslogServer:
    """UDP Syslog server that listens for logs and stores them."""

    def __init__(self, host="0.0.0.0", port=514):
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        self.log_count = 0

    def start(self):
        """Start the syslog server."""
        # Create a UDP socket
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind((self.host, self.port))

        self.running = True
        print(f"\n[Syslog Server] ✓ Listening on {self.host}:{self.port}")
        print("[Syslog Server] Waiting for logs...\n")

        # Listen for messages in a loop
        try:
            while self.running:
                # Receive up to 1024 bytes from any sender
                data, addr = self.socket.recvfrom(1024)
                sender_ip = addr[0]

                # Parse the syslog message
                self._process_syslog(data.decode('utf-8', errors='ignore'), sender_ip)
        except KeyboardInterrupt:
            print("\n[Syslog Server] Shutting down...")
            self.stop()
        except Exception as e:
            print(f"[ERROR] Server error: {e}")
            self.stop()

    def _process_syslog(self, raw_message, sender_ip):
        """Parse a syslog message and extract components."""
        try:
            # Remove priority (e.g., <134>)
            if raw_message.startswith('<'):
                priority_end = raw_message.find('>')
                priority = raw_message[1:priority_end]  # Extract the priority number
                message = raw_message[priority_end + 1:]
            else:
                message = raw_message

            # Split the message into parts
            parts = message.split(' ', 5)  # Split into: timestamp (3 parts) + host + service + message
            if len(parts) >= 5:
                month, day, time_str = parts[0], parts[1], parts[2]
                host = parts[3]
                # Extract service name (e.g., sshd[1234] -> sshd)
                service_part = parts[4]
                service = service_part.split('[')[0] if '[' in service_part else service_part
                log_message = parts[5] if len(parts) > 5 else ""
            else:
                # Fallback: use defaults if parsing fails
                month, day, time_str = datetime.now().strftime("%b %d %H:%M:%S").split()
                host = sender_ip
                service = "unknown"
                log_message = message

            # Create timestamp (use current year for simplicity)
            timestamp = f"{month} {day} {time_str}"

            # Store in database
            insert_log(timestamp, host, service, log_message)

            # Log to console
            self.log_count += 1
            print(f"[+] Log #{self.log_count}: {host} / {service}")
            print(f"    Message: {log_message[:80]}...")
            print()

        except Exception as e:
            print(f"[ERROR] Failed to parse syslog: {e}")

    def stop(self):
        """Stop the syslog server."""
        self.running = False
        if self.socket:
            self.socket.close()
        print(f"[Syslog Server] Stopped. Received {self.log_count} logs total.")


def main():
    """Entry point: Initialize database and start server."""
    print("\n" + "="*60)
    print("CYBERSECURITY LAB - SYSLOG SERVER")
    print("="*60)

    # Create database tables
    print("[*] Initializing database...")
    create_tables()

    # Start the syslog server
    print("[*] Starting syslog server...")
    server = SyslogServer(host="127.0.0.1", port=514)

    # Note: On Linux/WSL, port 514 requires sudo. Use 10514 otherwise.
    # For Windows testing, we'll use port 10514
    server.port = 10514
    server.host = "127.0.0.1"

    server.start()


if __name__ == "__main__":
    main()
