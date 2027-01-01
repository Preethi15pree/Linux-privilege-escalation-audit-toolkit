import os
import pwd
import stat
import subprocess

def get_check_paths():
    paths = [
        "/etc/passwd",
        "/etc/shadow",
        "/etc/sudoers",
        "/etc/crontab",
        "/etc/cron.d",
        "/etc/cron.daily",
        "/etc/systemd/system",
        "/var/log",
        "/usr/bin",
        "/usr/sbin"
    ]

    sudo_user = os.environ.get("SUDO_USER")

    if sudo_user:
        try:
            user_home = pwd.getpwnam(sudo_user).pw_dir
        except KeyError:
            user_home = os.path.expanduser("~")
    else:
        user_home = os.path.expanduser("~")

    paths.append(user_home)
    return paths


def check_permissions(path):
    try:
        info = os.stat(path)
        permissions = stat.S_IMODE(info.st_mode)

        world_writable = bool(permissions & stat.S_IWOTH)
        sticky = bool(info.st_mode & stat.S_ISVTX)
        is_directory = stat.S_ISDIR(info.st_mode)

        if world_writable and sticky and is_directory:
            status = "REVIEW: Sticky world-writable directory"
        elif world_writable:
            status = "WARNING: World-writable"
        else:
            status = "No world-write permission detected"

        print(
            f"{path} | Mode: {permissions:04o} "
            f"| Owner ID: {info.st_uid} "
            f"| Group ID: {info.st_gid} "
            f"| {status}"
        )

    except OSError as error:
        print(f"{path} | Could not inspect: {error}")


def scan_world_writable():
    findings = []

    command = [
        "find", "/", "-xdev",
        "(", "-type", "f", "-o", "-type", "d", ")",
        "-perm", "-0002", "-print"
    ]

    print("\n===== WORLD-WRITABLE FILES AND DIRECTORIES =====")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=180,
            check=False
        )

        findings = result.stdout.splitlines()

        if result.returncode != 0 or result.stderr:
            print("[!] Warning: Scan may be incomplete.")
            if result.stderr:
                print(result.stderr.strip()[:1000])

        if findings:
            for path in findings:
                check_permissions(path)
        else:
            print("[+] No world-writable paths were reported.")

    except subprocess.TimeoutExpired:
        print("[!] World-writable scan timed out.")
    except OSError as error:
        print(f"[!] Scan error: {error}")

    print(f"\n[+] World-writable paths found: {len(findings)}")
    return findings


def scan_sensitive_paths():
    print("\n===== SENSITIVE PATH PERMISSIONS =====")

    for path in get_check_paths():
        if os.path.exists(path):
            check_permissions(path)
        else:
            print(f"{path} | Not present")


def scan_file_permissions():
    print("\n================================================")
    print("       FILE PERMISSIONS SECURITY AUDIT")
    print("================================================")
    print("[+] Detection-only mode")
    print("[+] Checking world-writable paths...")

    findings = scan_world_writable()
    scan_sensitive_paths()

    print("\n[+] File permissions audit completed.")
    print("[+] No permissions or files were changed.")

    return findings


if __name__ == "__main__":
    scan_file_permissions()
