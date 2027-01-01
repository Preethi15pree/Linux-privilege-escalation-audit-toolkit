import os
import stat
from pathlib import Path

CRON_PATHS = [
    "/etc/crontab",
    "/etc/cron.d",
    "/etc/cron.hourly",
    "/etc/cron.daily",
    "/etc/cron.weekly",
    "/etc/cron.monthly",
    "/var/spool/cron/crontabs"
]


def inspect_path(path):
    try:
        info = os.stat(path)
        mode = stat.S_IMODE(info.st_mode)

        group_writable = bool(mode & stat.S_IWGRP)
        world_writable = bool(mode & stat.S_IWOTH)

        if group_writable or world_writable:
            status = "REVIEW: Writable by group or others"
        else:
            status = "No group/world write permission detected"

        print(
            f"{path} | Mode: {mode:04o} "
            f"| Owner ID: {info.st_uid} | {status}"
        )

    except OSError as error:
        print(f"{path} | Could not inspect: {error}")


def audit_cron():
    print("\n============================================")
    print("          CRON JOB SECURITY AUDIT")
    print("============================================")
    print("[+] Detection-only mode")

    if os.geteuid() != 0:
        print("[!] Run this module with sudo for a more complete audit.")

    print("\n===== CRON FILES AND DIRECTORIES =====")

    for item in CRON_PATHS:
        path = Path(item)

        if not path.exists():
            print(f"{item} | Not present")
            continue

        inspect_path(item)

        if path.is_dir():
            try:
                for child in sorted(path.iterdir()):
                    inspect_path(str(child))
            except OSError as error:
                print(f"[!] Cannot list {item}: {error}")

    print("\n[+] Cron audit completed.")
    print("[+] No cron jobs or system files were changed.")


if __name__ == "__main__":
    audit_cron()
