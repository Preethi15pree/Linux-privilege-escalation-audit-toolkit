import os
import subprocess
from pathlib import Path

SUDOERS_FILES = [
    Path("/etc/sudoers"),
    Path("/etc/sudoers.d")
]


def get_audit_user():
    return os.environ.get("SUDO_USER") or os.environ.get("USER", "unknown")


def inspect_sudo_permissions(username):
    print("\n===== SUDO PRIVILEGES =====")

    if os.geteuid() != 0:
        print("[!] Run this module with sudo to inspect privileges.")
        return

    try:
        result = subprocess.run(
            ["sudo", "-l", "-U", username],
            capture_output=True,
            text=True,
            timeout=30,
            check=False
        )

        output = result.stdout.strip()

        if result.returncode == 0 and output:
            print(output)

            if "NOPASSWD" in output:
                print("\n[!] NOPASSWD permission detected.")
            else:
                print("\n[+] No NOPASSWD permission shown.")

        else:
            print("[!] Could not retrieve sudo privileges.")
            if result.stderr:
                print(result.stderr.strip())

    except subprocess.TimeoutExpired:
        print("[!] Sudo permission check timed out.")
    except OSError as error:
        print(f"[!] Sudo check error: {error}")


def inspect_sudoers_files():
    print("\n===== SUDOERS CONFIGURATION REVIEW =====")

    for path in SUDOERS_FILES:
        if not path.exists():
            print(f"{path} | Not present")
            continue

        files = [path] if path.is_file() else sorted(path.iterdir())

        for file_path in files:
            if not file_path.is_file():
                continue

            try:
                with file_path.open("r", encoding="utf-8", errors="replace") as file:
                    for line_number, line in enumerate(file, start=1):
                        entry = line.strip()

                        if not entry or entry.startswith("#"):
                            continue

                        if "NOPASSWD" in entry:
                            print(
                                f"[REVIEW] {file_path}:{line_number} "
                                f"| NOPASSWD rule found"
                            )

            except OSError as error:
                print(f"[!] Cannot inspect {file_path}: {error}")


def run_sudo_audit():
    username = get_audit_user()

    print("\n============================================")
    print("       SUDO PRIVILEGES SECURITY AUDIT")
    print("============================================")
    print("[+] Detection-only mode")
    print(f"[+] Auditing user: {username}")

    inspect_sudo_permissions(username)
    inspect_sudoers_files()

    print("\n[+] Sudo audit completed.")
    print("[+] No sudo permissions or configuration files were changed.")


if __name__ == "__main__":
    run_sudo_audit()
