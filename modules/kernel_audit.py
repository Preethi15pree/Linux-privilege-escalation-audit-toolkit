import platform
import subprocess


def get_package_info():
    result = subprocess.run(
        ["apt-cache", "policy", "linux-image-amd64"],
        capture_output=True,
        text=True
    )

    installed = "Unknown"
    candidate = "Unknown"

    for line in result.stdout.splitlines():
        line = line.strip()

        if line.startswith("Installed:"):
            installed = line.split(":", 1)[1].strip()

        elif line.startswith("Candidate:"):
            candidate = line.split(":", 1)[1].strip()

    return installed, candidate


def main():
    print("\n============================================")
    print("          KERNEL SECURITY AUDIT")
    print("============================================")
    print("[+] Detection-only mode")

    running_kernel = platform.release()
    installed, candidate = get_package_info()

    print(f"\n[+] Running kernel: {running_kernel}")
    print(f"[+] Installed package: {installed}")
    print(f"[+] Candidate package: {candidate}")

    if installed == "Unknown" or candidate == "Unknown":
        print("[!] Could not determine package versions.")

    elif candidate == "(none)":
        print("[!] No candidate package available.")

    else:
        comparison = subprocess.run(
            ["dpkg", "--compare-versions", installed, "lt", candidate]
        )

        if comparison.returncode == 0:
            print("[REVIEW] Kernel package update available.")
            print("[+] Recommended action: Review and plan kernel update.")

        else:
            print("[+] No newer kernel package candidate detected.")

    print("\n[+] Audit completed. No system changes made.")


if __name__ == "__main__":
    main()