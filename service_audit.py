import os
import stat

SERVICE_DIRS = [
    "/etc/systemd/system",
    "/usr/lib/systemd/system"
]

def main():
    print("\n============================================")
    print("       SYSTEMD SERVICE SECURITY AUDIT")
    print("============================================")
    print("[+] Detection-only mode")

    checked = 0
    findings = 0
    seen = set()

    for directory in SERVICE_DIRS:
        if not os.path.isdir(directory):
            continue

        for root, dirs, files in os.walk(directory):
            for name in files:
                if not name.endswith(".service"):
                    continue

                path = os.path.join(root, name)

                try:
                    if os.path.islink(path):
                        continue

                    real_path = os.path.realpath(path)

                    if real_path in seen:
                        continue

                    seen.add(real_path)

                    info = os.lstat(path)

                    if not stat.S_ISREG(info.st_mode):
                        continue

                    checked += 1
                    mode = stat.S_IMODE(info.st_mode)

                    if mode & (stat.S_IWGRP | stat.S_IWOTH):
                        print(
                            f"[REVIEW] Writable service file: {path}"
                        )
                        print(
                            f"         Permissions: {mode:04o}"
                        )
                        print(
                            f"         Owner UID: {info.st_uid}"
                        )

                        findings += 1

                except OSError:
                    print(f"[!] Could not inspect: {path}")

    print(f"\n[+] Service files checked: {checked}")
    print(f"[+] Files requiring review: {findings}")
    print("[+] Audit completed. No files changed.")

if __name__ == "__main__":
    main()
