import os
import subprocess

RISKY_BINARIES = {
    "find", "bash", "sh", "awk", "perl",
    "python", "python3", "vim", "nmap"
}


def scan_suid_sgid():
    findings = []

    print("\n===== SUID / SGID AUDIT =====")
    print("[+] Scanning system files. Please wait...")

    commands = [
        ("SUID", ["find", "/", "-xdev", "-type", "f", "-perm", "-4000", "-print"]),
        ("SGID", ["find", "/", "-xdev", "-type", "f", "-perm", "-2000", "-print"])
    ]

    for permission_type, command in commands:
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=120,
                check=False
            )

            if result.returncode not in (0, 1):
                print(f"[!] Some paths could not be scanned for {permission_type}.")

            for path in result.stdout.splitlines():
                if not path:
                    continue

                binary_name = os.path.basename(path)

                status = (
                    "REVIEW REQUIRED"
                    if binary_name in RISKY_BINARIES
                    else "Standard review"
                )

                findings.append({
                    "type": permission_type,
                    "path": path,
                    "status": status
                })

        except subprocess.TimeoutExpired:
            print(f"[!] {permission_type} scan timed out.")
        except OSError as error:
            print(f"[!] {permission_type} scan error: {error}")

    for finding in findings:
        print(
            f"[{finding['type']}] {finding['path']} "
            f"| {finding['status']}"
        )

    print(f"\n[+] Total SUID/SGID findings: {len(findings)}")
    print("[+] Scan completed. No permissions were changed.")

    return findings


if __name__ == "__main__":
    scan_suid_sgid()
