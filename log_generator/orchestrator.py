"""
Orchestrator - Run all attack simulations in sequence.

This script runs all 5 attack categories:
1. SSH Attacks
2. Privilege Escalation
3. Malware/Backdoors
4. Web Attacks
5. Lateral Movement

Perfect for testing your SIEM dashboard in real-time.
"""

import sys
import time
from ssh_attacks import run_ssh_attack_simulation
from privesc import run_privesc_attack_simulation
from malware import run_malware_attack_simulation
from web_attacks import run_web_attack_simulation
from lateral_movement import run_lateral_movement_simulation


def main():
    """Run all attack simulations."""
    print("\n" + "="*70)
    print("CYBER RANGE LAB - COMPLETE ATTACK SIMULATION SUITE")
    print("="*70)
    print("\nRunning all 5 attack categories...")
    print("Watch your Flask dashboard: http://localhost:5000")
    print("\nPress Ctrl+C to stop\n")

    try:
        # Run each attack category with delay between them
        print("[1/5] SSH Attacks...")
        run_ssh_attack_simulation()
        time.sleep(5)

        print("\n[2/5] Privilege Escalation Attacks...")
        run_privesc_attack_simulation()
        time.sleep(5)

        print("\n[3/5] Malware Attacks...")
        run_malware_attack_simulation()
        time.sleep(5)

        print("\n[4/5] Web Application Attacks...")
        run_web_attack_simulation()
        time.sleep(5)

        print("\n[5/5] Lateral Movement Attacks...")
        run_lateral_movement_simulation()

        print("\n" + "="*70)
        print("✓ ALL ATTACK SIMULATIONS COMPLETE")
        print("="*70)
        print("\nCheck your dashboard: http://localhost:5000")
        print("You should see alerts for each attack category")
        print("\nAttacks simulated:")
        print("  - SSH Brute Force (SSH_BRUTE_FORCE)")
        print("  - Privilege Escalation (PRIVILEGE_ESCALATION)")
        print("  - Malware Signatures (MALWARE_SIGNATURE)")
        print("  - Web Attacks (logs in HTTP logs)")
        print("  - Lateral Movement (unusual IPs)")

    except KeyboardInterrupt:
        print("\n\n[*] Simulation interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Simulation failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
