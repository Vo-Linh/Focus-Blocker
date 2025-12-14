import psutil
import time
from threading import Thread, Event
from PyQt5.QtCore import QObject, pyqtSignal

class AppBlocker(QObject):
    app_blocked_signal = pyqtSignal(str)  # Signal when app is blocked

    def __init__(self, config_manager):
        super().__init__()
        self.config_manager = config_manager
        self.monitoring = False
        self.monitor_thread = None
        self.stop_event = Event()

    def start_monitoring(self):
        """Start monitoring for blocked applications"""
        if not self.monitoring:
            self.monitoring = True
            self.stop_event.clear()
            self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()

    def stop_monitoring(self):
        """Stop monitoring for blocked applications"""
        if self.monitoring:
            self.monitoring = False
            self.stop_event.set()
            if self.monitor_thread:
                self.monitor_thread.join(timeout=2)

    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.monitoring and not self.stop_event.is_set():
            try:
                self._check_blocked_apps()
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
            time.sleep(1)  # Check every second

    def _check_blocked_apps(self):
        """Check running processes and terminate blocked ones"""
        if not self.config_manager.config['blocking_enabled']:
            return

        blocked_apps = self.config_manager.config['blocked_apps']
        if not blocked_apps:
            return

        for proc in psutil.process_iter(['name', 'exe']):
            try:
                proc_name = proc.info['name']
                proc_exe = proc.info['exe']

                for blocked_app in blocked_apps:
                    blocked_app_lower = blocked_app.lower()

                    # Check if process name matches
                    if proc_name and blocked_app_lower in proc_name.lower():
                        self._handle_blocked_app(proc, blocked_app)
                        break

                    # Check if executable path matches
                    if proc_exe and blocked_app_lower in proc_exe.lower():
                        self._handle_blocked_app(proc, blocked_app)
                        break

            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

    def _handle_blocked_app(self, process, app_name):
        """Handle a blocked application"""
        try:
            # Emit signal to show dialog
            self.app_blocked_signal.emit(app_name)
            # Terminate the process
            process.terminate()
            # Wait a bit and kill if still alive
            try:
                process.wait(timeout=3)
            except psutil.TimeoutExpired:
                process.kill()
        except Exception as e:
            print(f"Error terminating process: {e}")

    def is_app_running(self, app_name):
        """Check if an application is currently running"""
        app_name_lower = app_name.lower()
        for proc in psutil.process_iter(['name', 'exe']):
            try:
                proc_name = proc.info['name']
                proc_exe = proc.info['exe']

                if proc_name and app_name_lower in proc_name.lower():
                    return True
                if proc_exe and app_name_lower in proc_exe.lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False
