import platform
import os
import pwd
import grp

def collect_system_info():
    info = {}
    username = os.environ.get("SUDO_USER", pwd.getpwuid(os.getuid()).pw_name)
    current_user = pwd.getpwnam(username)
    info["Username"] = current_user.pw_name
    info["User ID"] = current_user.pw_uid
    info["Primary Group"] = grp.getgrgid(current_user.pw_gid).gr_name
    info["Operating System"] = platform.system()
    info["Distribution"] = platform.freedesktop_os_release().get("PRETTY_NAME", "Unknown")
    info["Kernel Version"] = platform.release()
    info["Architecture"] = platform.machine()
    return info

def display_system_info():
    print("\n===== SYSTEM INFORMATION =====")
    info = collect_system_info()
    for key, value in info.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    display_system_info()