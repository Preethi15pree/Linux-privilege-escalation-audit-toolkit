#!/usr/bin/env python3

from datetime import datetime
import sys

from modules.system_info import display_system_info
from modules.suid_sgid import scan_suid_sgid
from modules.file_permissions import scan_file_permissions
from modules.sudo_audit import run_sudo_audit
from modules.cron_audit import audit_cron
from modules.service_audit import main as run_service_audit
from modules.kernel_audit import main as run_kernel_audit


def display_banner():
    print("=" * 60)
    print("       LINUX PRIVILEGE ESCALATION AUDIT TOOLKIT")
    print("=" * 60)
    print("Mode: Detection Only")
    print("Started:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)


def run_audit(name, function):
    print("\n\n" + "=" * 60)
    print(f"STARTING: {name}")
    print("=" * 60)

    try:
        function()
        print(f"[+] {name} completed.")
        return True
    except Exception as error:
        print(f"[!] {name} failed: {error}")
        return False


def main():
    display_banner()

    audits = [
        ("System Information Audit", display_system_info),
        ("SUID/SGID Audit", scan_suid_sgid),
        ("File Permissions Audit", scan_file_permissions),
        ("Sudo Permissions Audit", run_sudo_audit),
        ("Cron Security Audit", audit_cron),
        ("Systemd Service Audit", run_service_audit),
        ("Kernel Security Audit", run_kernel_audit)
    ]

    failed = []

    for name, function in audits:
        if not run_audit(name, function):
            failed.append(name)

    print("\n" + "=" * 60)

    if failed:
        print("AUDIT FINISHED WITH ERRORS")
        print("Failed modules:")
        for name in failed:
            print(f" - {name}")
        print("Please review the error messages above.")
        print("=" * 60)
        return 1

    print("ALL SEVEN AUDIT MODULES COMPLETED")
    print("Detection-only mode")
    print("No system changes were intended.")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
