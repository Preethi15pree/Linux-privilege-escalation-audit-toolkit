import tkinter as tk
from tkinter import scrolledtext
import subprocess
import threading
import sys
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

root = tk.Tk()
root.title("Linux Privilege Escalation Audit Toolkit")
root.geometry("1100x750")
root.configure(bg="#111827")

header = tk.Frame(root, bg="#1f2937")
header.pack(fill="x")

tk.Label(
    header,
    text="LINUX PRIVILEGE ESCALATION AUDIT TOOLKIT",
    font=("Arial", 19, "bold"),
    fg="white",
    bg="#1f2937"
).pack(pady=(15, 4))

tk.Label(
    header,
    text="Security Assessment | Detection Only",
    font=("Arial", 10),
    fg="#9ca3af",
    bg="#1f2937"
).pack()

content = tk.Frame(root, bg="#111827")
content.pack(fill="both", expand=True, padx=25, pady=20)

tk.Label(
    content,
    text="Security Audit Dashboard",
    font=("Arial", 17, "bold"),
    fg="white",
    bg="#111827"
).pack(anchor="w", pady=(0, 10))

modules = [
    "1. System Information Audit",
    "2. SUID/SGID Audit",
    "3. File Permissions Audit",
    "4. Sudo Permissions Audit",
    "5. Cron Security Audit",
    "6. Systemd Service Audit",
    "7. Kernel Security Audit"
]

for module in modules:
    tk.Label(
        content,
        text=module,
        font=("Arial", 10),
        fg="#e5e7eb",
        bg="#1f2937",
        anchor="w",
        padx=12,
        pady=5
    ).pack(fill="x", pady=2)

status_label = tk.Label(
    content,
    text="Status: Ready | Detection Only",
    font=("Arial", 10, "bold"),
    fg="#34d399",
    bg="#111827"
)
status_label.pack(anchor="w", pady=10)

output = scrolledtext.ScrolledText(
    content,
    height=15,
    bg="#0b1220",
    fg="#d1d5db",
    insertbackground="white",
    font=("Courier", 9),
    wrap="word"
)
output.pack(fill="both", expand=True, pady=5)

def run_audit():
    start_button.config(state="disabled")
    status_label.config(text="Status: Audit running...", fg="#fbbf24")
    output.delete("1.0", tk.END)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    report_file = REPORT_DIR / f"audit_{timestamp}.txt"

    output.insert(tk.END, "Starting security audit...\n")
    output.insert(tk.END, "Mode: Detection Only\n")
    output.insert(tk.END, f"Report: {report_file.name}\n\n")

    def worker():
        try:
            with open(report_file, "w", encoding="utf-8") as report:
                report.write("LINUX PRIVILEGE ESCALATION AUDIT TOOLKIT\n")
                report.write("Mode: Detection Only\n")
                report.write(f"Started: {datetime.now()}\n\n")

                process = subprocess.Popen(
                    [sys.executable, "-u", "main.py"],
                    cwd=BASE_DIR,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                limitations = []
                for line in process.stdout:
                    lower_line = line.lower()
                    if any(marker in lower_line for marker in (
                        "permission denied",
                        "run this module with sudo",
                        "scan may be incomplete",
                        "cannot inspect",
                        "cannot list"
                    )):
                        limitations.append(line.strip())

                    report.write(line)
                    report.flush()
                    root.after(0, lambda text=line: (
                        output.insert(tk.END, text),
                        output.see(tk.END)
                    ))

                return_code = process.wait()

                report.write(f"\nExit code: {return_code}\n")

            if return_code == 0 and limitations:
                message = (
                    f"Status: Completed with limitations ({len(limitations)} warnings) | Saved: {report_file.name}",
                    "#fbbf24"
                )
            elif return_code == 0:
                message = (
                    f"Status: Audit finished | Saved: {report_file.name}",
                    "#34d399"
                )
            else:
                message = (
                    f"Status: Audit exited with code {return_code}",
                    "#f87171"
                )

        except Exception as error:
            message = (f"Status: Error: {error}", "#f87171")

        root.after(0, lambda: (
            status_label.config(text=message[0], fg=message[1]),
            start_button.config(state="normal")
        ))

    threading.Thread(target=worker, daemon=True).start()


start_button = tk.Button(
    content,
    text="START AUDIT",
    command=run_audit,
    font=("Arial", 11, "bold"),
    bg="#2563eb",
    fg="white",
    padx=20,
    pady=8,
    cursor="hand2"
)
start_button.pack(anchor="w", pady=10)

root.mainloop()
