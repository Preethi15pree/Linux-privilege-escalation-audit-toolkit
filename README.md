# Linux Privilege Escalation Audit Toolkit

A Python-based Linux security auditing toolkit designed to identify potential privilege escalation risks through automated, detection-only security checks.

## Overview

The toolkit performs seven security audit modules and provides both a graphical dashboard and a command-line interface.

It is designed for security assessment and defensive auditing. It does not intentionally modify system configurations or exploit detected weaknesses.

## Audit Modules

1. **System Information Audit**: Collects operating system, kernel, and user information.
2. **SUID/SGID Audit**: Identifies SUID and SGID files for security review.
3. **File Permissions Audit**: Checks potentially risky file and directory permissions.
4. **Sudo Permissions Audit**: Reviews sudo privileges and NOPASSWD rules.
5. **Cron Security Audit**: Checks cron-related paths and permissions.
6. **Systemd Service Audit**: Reviews systemd service file permissions.
7. **Kernel Security Audit**: Collects kernel package information and checks for available updates.

## Technology Stack

- Python 3
- Tkinter
- Linux / Kali Linux
- Python standard library
- unittest and unittest.mock

## Project Structure

```text
linux-privilege-audit/
├── main.py
├── gui.py
├── modules/
│   ├── system_info.py
│   ├── suid_sgid.py
│   ├── file_permissions.py
│   ├── sudo_audit.py
│   ├── cron_audit.py
│   ├── service_audit.py
│   └── kernel_audit.py
├── tests/
├── reports/
└── screenshots/

```

## Requirements

- Linux operating system
- Python 3
- Tkinter for the graphical interface

## Installation

```bash
cd ~/linux-privilege-audit
python3 --version
python3 -c "import tkinter; print('Tkinter available')"
```

## Usage

### Graphical Interface

```bash
python3 gui.py
```

### Command-Line Interface

```bash
python3 main.py
```

For checks requiring elevated read permissions:

```bash
sudo python3 -u main.py
```

Avoid running the GUI or user-writable project files as root.

## Automated Testing

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The current test suite contains 29 unit tests, all of which passed in the development environment.

The test suite can also be executed using pytest:

```bash
python3 -m pytest -v
```

All 29 tests passed during verification.

## Reports

When running the toolkit without elevated privileges, some protected system files and directories may not be accessible. These permission warnings indicate limited visibility and do not necessarily indicate a security vulnerability. Run the CLI with sudo when elevated read access is required.

The GUI automatically saves timestamped audit reports in the reports/ directory.

Review findings manually. A flagged permission or configuration does not automatically indicate an exploitable vulnerability.

## Screenshots

The screenshots/ directory contains evidence of the toolkit dashboard, CLI execution, audit module results, source code, and testing.
## Security Notes

- Detection-only operation.
- No intentional system configuration changes.
- Run audits only on systems you own or are authorized to assess.
- Some checks require elevated permissions for complete visibility.
- Review findings before making security changes.

## Disclaimer

This toolkit is intended for educational purposes and authorized defensive security assessments. Results support manual security review and do not guarantee that a system is secure.
