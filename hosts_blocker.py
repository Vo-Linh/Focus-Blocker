import os
import platform
import subprocess

class HostsBlocker:
    def __init__(self):
        self.hosts_file = self.get_hosts_file_path()
        self.marker_start = "# BEGIN FOCUS BLOCKER"
        self.marker_end = "# END FOCUS BLOCKER"
        self.redirect_ip = "127.0.0.1"

    def get_hosts_file_path(self):
        """Get the hosts file path based on OS"""
        if platform.system() == "Windows":
            return r"C:\Windows\System32\drivers\etc\hosts"
        else:  # macOS and Linux
            return "/etc/hosts"

    def read_hosts_file(self):
        """Read current hosts file content"""
        try:
            with open(self.hosts_file, 'r') as f:
                return f.read()
        except PermissionError:
            raise PermissionError("Need administrator/root privileges to read hosts file")
        except Exception as e:
            raise Exception(f"Error reading hosts file: {e}")

    def write_hosts_file(self, content):
        """Write content to hosts file"""
        try:
            with open(self.hosts_file, 'w') as f:
                f.write(content)
            self.flush_dns_cache()
        except PermissionError:
            raise PermissionError("Need administrator/root privileges to modify hosts file")
        except Exception as e:
            raise Exception(f"Error writing hosts file: {e}")

    def flush_dns_cache(self):
        """Flush DNS cache to apply changes immediately"""
        try:
            if platform.system() == "Darwin":  # macOS
                subprocess.run(['dscacheutil', '-flushcache'], check=False)
                subprocess.run(['killall', '-HUP', 'mDNSResponder'], check=False)
            elif platform.system() == "Linux":
                subprocess.run(['systemctl', 'restart', 'nscd'], check=False)
            elif platform.system() == "Windows":
                subprocess.run(['ipconfig', '/flushdns'], check=False)
        except:
            pass  # Ignore errors in DNS flushing

    def get_blocking_section(self, websites):
        """Generate the blocking section for hosts file"""
        if not websites:
            return ""

        lines = [self.marker_start]
        for website in websites:
            # Block both www and non-www versions
            lines.append(f"{self.redirect_ip} {website}")
            if not website.startswith('www.'):
                lines.append(f"{self.redirect_ip} www.{website}")
        lines.append(self.marker_end)
        return '\n'.join(lines) + '\n'

    def remove_blocking_section(self, content):
        """Remove existing blocking section from hosts file content"""
        lines = content.split('\n')
        result = []
        skip = False

        for line in lines:
            if self.marker_start in line:
                skip = True
            elif self.marker_end in line:
                skip = False
                continue
            elif not skip:
                result.append(line)

        return '\n'.join(result)

    def enable_blocking(self, websites):
        """Add websites to hosts file for blocking"""
        try:
            content = self.read_hosts_file()
            # Remove old blocking section if exists
            content = self.remove_blocking_section(content)
            # Add new blocking section
            blocking_section = self.get_blocking_section(websites)
            if blocking_section:
                content = content.rstrip() + '\n\n' + blocking_section
            self.write_hosts_file(content)
            return True, "Blocking enabled successfully"
        except PermissionError:
            return False, "Permission denied. Run the application with sudo/admin privileges"
        except Exception as e:
            return False, f"Error enabling blocking: {e}"

    def disable_blocking(self):
        """Remove blocking section from hosts file"""
        try:
            content = self.read_hosts_file()
            content = self.remove_blocking_section(content)
            self.write_hosts_file(content)
            return True, "Blocking disabled successfully"
        except PermissionError:
            return False, "Permission denied. Run the application with sudo/admin privileges"
        except Exception as e:
            return False, f"Error disabling blocking: {e}"

    def is_blocking_active(self):
        """Check if blocking is currently active"""
        try:
            content = self.read_hosts_file()
            return self.marker_start in content
        except:
            return False
