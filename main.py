#!/usr/bin/env python3
import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QLineEdit,
                             QListWidget, QTabWidget, QMessageBox, QCheckBox,
                             QSystemTrayIcon, QMenu, QAction, QDialog,
                             QDialogButtonBox, QTextEdit, QListWidgetItem,
                             QFrame, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QTimer, QSize, pyqtSignal
from PyQt5.QtGui import QIcon, QFont, QColor, QPalette, QPixmap, QPainter, QBrush

from config_manager import ConfigManager
from hosts_blocker import HostsBlocker
from app_blocker import AppBlocker


class ReminderDialog(QDialog):
    """Dialog shown when user tries to access blocked content"""
    def __init__(self, parent, blocked_item, todos):
        super().__init__(parent)
        self.setWindowTitle("⏸ Focus Reminder")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setMinimumHeight(300)

        # Modern styling
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f5f7;
            }
            QLabel {
                color: #1d1d1f;
            }
            QPushButton {
                background-color: #007AFF;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #0051D5;
            }
            QPushButton#secondaryButton {
                background-color: #e5e5e7;
                color: #1d1d1f;
            }
            QPushButton#secondaryButton:hover {
                background-color: #d1d1d6;
            }
            QTextEdit {
                background-color: white;
                border: 1px solid #d1d1d6;
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # Header
        header = QLabel("⚠️ Wait a moment...")
        header.setFont(QFont("SF Pro Display", 24, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        # Message
        message = QLabel(f"You're trying to access: <b style='color: #FF3B30;'>{blocked_item}</b>")
        message.setWordWrap(True)
        message.setFont(QFont("SF Pro Text", 14))
        message.setAlignment(Qt.AlignCenter)
        layout.addWidget(message)

        # Question
        question = QLabel("Do you really need to check this right now?")
        question.setFont(QFont("SF Pro Text", 16, QFont.Medium))
        question.setAlignment(Qt.AlignCenter)
        question.setStyleSheet("color: #1d1d1f; margin: 10px 0;")
        layout.addWidget(question)

        # To-do list
        pending_todos = [t for t in todos if not t['completed']]
        if pending_todos:
            todo_header = QLabel("📝 Your pending tasks:")
            todo_header.setFont(QFont("SF Pro Text", 13, QFont.Medium))
            layout.addWidget(todo_header)

            todo_list = QTextEdit()
            todo_list.setReadOnly(True)
            todo_text = ""
            for todo in pending_todos:
                todo_text += f"• {todo['text']}\n"
            todo_list.setPlainText(todo_text.strip())
            todo_list.setMaximumHeight(120)
            layout.addWidget(todo_list)
        else:
            congrats = QLabel("✅ No pending tasks. Great job!")
            congrats.setFont(QFont("SF Pro Text", 13))
            congrats.setStyleSheet("color: #34C759; padding: 15px; background-color: #E8F5E9; border-radius: 8px;")
            congrats.setAlignment(Qt.AlignCenter)
            layout.addWidget(congrats)

        layout.addStretch()

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        no_button = QPushButton("← Back to Work")
        no_button.setObjectName("secondaryButton")
        no_button.setMinimumHeight(44)
        no_button.clicked.connect(self.reject)
        button_layout.addWidget(no_button)

        yes_button = QPushButton("I Really Need This →")
        yes_button.setMinimumHeight(44)
        yes_button.clicked.connect(self.accept)
        button_layout.addWidget(yes_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)


class FocusBlockerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.hosts_blocker = HostsBlocker()
        self.app_blocker = AppBlocker(self.config_manager)

        # Connect app blocker signal
        self.app_blocker.app_blocked_signal.connect(self.show_blocked_app_reminder)

        self.init_ui()
        self.setup_system_tray()

        # Apply current blocking state
        if self.config_manager.config['blocking_enabled']:
            self.enable_blocking()

    def init_ui(self):
        self.setWindowTitle("🎯 Focus Blocker")
        self.setGeometry(100, 100, 700, 600)

        # Modern macOS-style UI
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f7;
            }
            QWidget {
                background-color: #f5f5f7;
                font-family: "Helvetica Neue", "Helvetica", "Arial", sans-serif;
            }
            QCheckBox {
                font-size: 15px;
                font-weight: 600;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 4px;
            }
            QCheckBox::indicator:unchecked {
                background-color: white;
                border: 2px solid #d1d1d6;
            }
            QCheckBox::indicator:checked {
                background-color: #007AFF;
                border: 2px solid #007AFF;
            }
            QTabWidget::pane {
                border: none;
                background-color: white;
                border-radius: 10px;
            }
            QTabBar::tab {
                background-color: #e5e5e7;
                color: #1d1d1f;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-size: 13px;
                font-weight: 500;
            }
            QTabBar::tab:selected {
                background-color: white;
                color: #007AFF;
            }
            QLineEdit {
                background-color: white;
                border: 1px solid #d1d1d6;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #007AFF;
            }
            QPushButton {
                background-color: #007AFF;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #0051D5;
            }
            QPushButton:pressed {
                background-color: #003D9F;
            }
            QPushButton#removeButton {
                background-color: #FF3B30;
            }
            QPushButton#removeButton:hover {
                background-color: #D32F2F;
            }
            QPushButton#clearButton {
                background-color: #FF9500;
            }
            QPushButton#clearButton:hover {
                background-color: #E68900;
            }
            QListWidget {
                background-color: white;
                border: 1px solid #d1d1d6;
                border-radius: 8px;
                padding: 5px;
                font-size: 13px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
            }
            QListWidget::item:selected {
                background-color: #007AFF;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #E5F1FB;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Header with control
        header_container = QFrame()
        header_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                padding: 15px;
            }
        """)
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(20, 15, 20, 15)

        # Title
        title = QLabel("Focus Blocker")
        title.setFont(QFont("SF Pro Display", 20, QFont.Bold))
        title.setStyleSheet("color: #1d1d1f;")
        header_layout.addWidget(title)

        # Control row
        control_layout = QHBoxLayout()
        self.blocking_checkbox = QCheckBox("Enable Focus Mode")
        self.blocking_checkbox.setChecked(self.config_manager.config['blocking_enabled'])
        self.blocking_checkbox.stateChanged.connect(self.toggle_blocking)
        control_layout.addWidget(self.blocking_checkbox)
        control_layout.addStretch()

        self.status_label = QLabel()
        self.update_status_label()
        control_layout.addWidget(self.status_label)

        header_layout.addLayout(control_layout)
        header_container.setLayout(header_layout)
        main_layout.addWidget(header_container)

        # Tabs
        tabs = QTabWidget()
        tabs.addTab(self.create_websites_tab(), "🌐 Websites")
        tabs.addTab(self.create_apps_tab(), "💻 Apps")
        tabs.addTab(self.create_todos_tab(), "✅ To-Do")

        main_layout.addWidget(tabs)
        central_widget.setLayout(main_layout)

    def create_websites_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Info label
        info = QLabel("Block distracting websites by adding them below:")
        info.setStyleSheet("color: #6e6e73; font-size: 13px; padding-bottom: 5px;")
        layout.addWidget(info)

        # Input area
        input_layout = QHBoxLayout()
        self.website_input = QLineEdit()
        self.website_input.setPlaceholderText("e.g., facebook.com, instagram.com")
        self.website_input.returnPressed.connect(self.add_website)
        self.website_input.setMinimumHeight(40)
        input_layout.addWidget(self.website_input, stretch=3)

        add_btn = QPushButton("➕ Add")
        add_btn.clicked.connect(self.add_website)
        add_btn.setMinimumWidth(100)
        add_btn.setMinimumHeight(40)
        input_layout.addWidget(add_btn)

        layout.addLayout(input_layout)

        # List
        self.websites_list = QListWidget()
        self.update_websites_list()
        layout.addWidget(self.websites_list)

        # Remove button
        remove_btn = QPushButton("🗑 Remove Selected")
        remove_btn.setObjectName("removeButton")
        remove_btn.clicked.connect(self.remove_website)
        remove_btn.setMinimumHeight(40)
        layout.addWidget(remove_btn)

        widget.setLayout(layout)
        return widget

    def create_apps_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Info label
        info = QLabel("Block distracting applications:")
        info.setStyleSheet("color: #6e6e73; font-size: 13px; padding-bottom: 5px;")
        layout.addWidget(info)

        # Input area
        input_layout = QHBoxLayout()
        self.app_input = QLineEdit()
        self.app_input.setPlaceholderText("e.g., Slack, Discord, Telegram")
        self.app_input.returnPressed.connect(self.add_app)
        self.app_input.setMinimumHeight(40)
        input_layout.addWidget(self.app_input, stretch=3)

        add_btn = QPushButton("➕ Add")
        add_btn.clicked.connect(self.add_app)
        add_btn.setMinimumWidth(100)
        add_btn.setMinimumHeight(40)
        input_layout.addWidget(add_btn)

        layout.addLayout(input_layout)

        # List
        self.apps_list = QListWidget()
        self.update_apps_list()
        layout.addWidget(self.apps_list)

        # Remove button
        remove_btn = QPushButton("🗑 Remove Selected")
        remove_btn.setObjectName("removeButton")
        remove_btn.clicked.connect(self.remove_app)
        remove_btn.setMinimumHeight(40)
        layout.addWidget(remove_btn)

        widget.setLayout(layout)
        return widget

    def create_todos_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Info label
        info = QLabel("Track tasks you need to complete before taking breaks:")
        info.setStyleSheet("color: #6e6e73; font-size: 13px; padding-bottom: 5px;")
        layout.addWidget(info)

        # Input area
        input_layout = QHBoxLayout()
        self.todo_input = QLineEdit()
        self.todo_input.setPlaceholderText("e.g., Finish project report, Review pull request")
        self.todo_input.returnPressed.connect(self.add_todo)
        self.todo_input.setMinimumHeight(40)
        input_layout.addWidget(self.todo_input, stretch=3)

        add_btn = QPushButton("➕ Add Task")
        add_btn.clicked.connect(self.add_todo)
        add_btn.setMinimumWidth(120)
        add_btn.setMinimumHeight(40)
        input_layout.addWidget(add_btn)

        layout.addLayout(input_layout)

        # Tip
        tip = QLabel("💡 Tip: Click on a task to mark it as completed")
        tip.setStyleSheet("color: #6e6e73; font-size: 12px; font-style: italic; padding: 5px;")
        layout.addWidget(tip)

        # List
        self.todos_list = QListWidget()
        self.todos_list.itemClicked.connect(self.toggle_todo)
        self.update_todos_list()
        layout.addWidget(self.todos_list)

        # Buttons
        btn_layout = QHBoxLayout()
        remove_btn = QPushButton("🗑 Remove Selected")
        remove_btn.setObjectName("removeButton")
        remove_btn.clicked.connect(self.remove_todo)
        remove_btn.setMinimumHeight(40)
        btn_layout.addWidget(remove_btn)

        clear_completed_btn = QPushButton("🧹 Clear Completed")
        clear_completed_btn.setObjectName("clearButton")
        clear_completed_btn.clicked.connect(self.clear_completed_todos)
        clear_completed_btn.setMinimumHeight(40)
        btn_layout.addWidget(clear_completed_btn)

        layout.addLayout(btn_layout)

        widget.setLayout(layout)
        return widget

    def update_websites_list(self):
        self.websites_list.clear()
        for website in self.config_manager.config['blocked_websites']:
            self.websites_list.addItem(website)

    def update_apps_list(self):
        self.apps_list.clear()
        for app in self.config_manager.config['blocked_apps']:
            self.apps_list.addItem(app)

    def update_todos_list(self):
        self.todos_list.clear()
        for todo in self.config_manager.config['todos']:
            status = "✓ " if todo['completed'] else "○ "
            item_text = status + todo['text']
            self.todos_list.addItem(item_text)

    def add_website(self):
        website = self.website_input.text().strip()
        if website:
            if self.config_manager.add_blocked_website(website):
                self.update_websites_list()
                self.website_input.clear()
                self.update_tray_menu()
                if self.config_manager.config['blocking_enabled']:
                    self.apply_hosts_blocking()
            else:
                QMessageBox.warning(self, "Warning", "Website already in list or invalid")

    def remove_website(self):
        current_item = self.websites_list.currentItem()
        if current_item:
            website = current_item.text()
            self.config_manager.remove_blocked_website(website)
            self.update_websites_list()
            self.update_tray_menu()
            if self.config_manager.config['blocking_enabled']:
                self.apply_hosts_blocking()

    def add_app(self):
        app = self.app_input.text().strip()
        if app:
            if self.config_manager.add_blocked_app(app):
                self.update_apps_list()
                self.app_input.clear()
                self.update_tray_menu()
            else:
                QMessageBox.warning(self, "Warning", "App already in list")

    def remove_app(self):
        current_item = self.apps_list.currentItem()
        if current_item:
            app = current_item.text()
            self.config_manager.remove_blocked_app(app)
            self.update_apps_list()
            self.update_tray_menu()

    def add_todo(self):
        todo_text = self.todo_input.text().strip()
        if todo_text:
            self.config_manager.add_todo(todo_text)
            self.update_todos_list()
            self.todo_input.clear()
            self.update_tray_menu()

    def remove_todo(self):
        current_row = self.todos_list.currentRow()
        if current_row >= 0:
            self.config_manager.remove_todo(current_row)
            self.update_todos_list()
            self.update_tray_menu()

    def toggle_todo(self, item):
        row = self.todos_list.row(item)
        self.config_manager.toggle_todo(row)
        self.update_todos_list()
        self.update_tray_menu()

    def clear_completed_todos(self):
        todos = self.config_manager.config['todos']
        self.config_manager.config['todos'] = [t for t in todos if not t['completed']]
        self.config_manager.save_config()
        self.update_todos_list()
        self.update_tray_menu()

    def toggle_blocking(self, state):
        if state == Qt.Checked:
            self.enable_blocking()
        else:
            self.disable_blocking()

    def enable_blocking(self):
        self.config_manager.set_blocking_enabled(True)
        self.apply_hosts_blocking()
        self.app_blocker.start_monitoring()
        self.update_status_label()
        self.blocking_checkbox.setChecked(True)
        self.update_tray_menu()

    def disable_blocking(self):
        self.config_manager.set_blocking_enabled(False)
        success, message = self.hosts_blocker.disable_blocking()
        self.app_blocker.stop_monitoring()
        self.update_status_label()
        self.blocking_checkbox.setChecked(False)
        self.update_tray_menu()
        if not success:
            QMessageBox.warning(self, "Warning", message)

    def apply_hosts_blocking(self):
        websites = self.config_manager.config['blocked_websites']
        success, message = self.hosts_blocker.enable_blocking(websites)
        if not success:
            QMessageBox.warning(self, "Warning", message)
            self.blocking_checkbox.setChecked(False)
            self.config_manager.set_blocking_enabled(False)

    def update_status_label(self):
        if self.config_manager.config['blocking_enabled']:
            self.status_label.setText("🎯 Focus Active")
            self.status_label.setStyleSheet("""
                color: #34C759;
                font-weight: 600;
                font-size: 14px;
                background-color: #E8F5E9;
                padding: 6px 12px;
                border-radius: 12px;
            """)
            # Update tray icon menu
            if hasattr(self, 'tray_icon'):
                self.tray_icon.setToolTip("Focus Blocker - Active")
        else:
            self.status_label.setText("💤 Focus Inactive")
            self.status_label.setStyleSheet("""
                color: #FF3B30;
                font-weight: 600;
                font-size: 14px;
                background-color: #FFEBEE;
                padding: 6px 12px;
                border-radius: 12px;
            """)
            # Update tray icon menu
            if hasattr(self, 'tray_icon'):
                self.tray_icon.setToolTip("Focus Blocker - Inactive")

    def show_blocked_app_reminder(self, app_name):
        """Show reminder dialog when blocked app is detected"""
        dialog = ReminderDialog(self, app_name, self.config_manager.config['todos'])
        result = dialog.exec_()

        if result == QDialog.Accepted:
            # User really needs to access it
            reply = QMessageBox.question(
                self,
                "Disable Blocking?",
                f"Would you like to temporarily disable blocking?\n\nYou can re-enable it later.",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.disable_blocking()

    def setup_system_tray(self):
        """Setup system tray/menubar icon"""
        self.tray_icon = QSystemTrayIcon(self)

        # Create a simple text-based icon (works on macOS menubar)
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setFont(QFont("SF Pro Text", 20))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "🎯")
        painter.end()
        self.tray_icon.setIcon(QIcon(pixmap))

        # Create menu
        tray_menu = QMenu()

        # Status indicator
        self.tray_status_action = QAction("Focus Mode: Inactive", self)
        self.tray_status_action.setEnabled(False)
        tray_menu.addAction(self.tray_status_action)

        tray_menu.addSeparator()

        # Show window
        show_action = QAction("🎯 Open Focus Blocker", self)
        show_action.triggered.connect(self.show_and_raise)
        tray_menu.addAction(show_action)

        # Toggle blocking
        self.toggle_action = QAction("🔒 Enable Focus Mode", self)
        self.toggle_action.triggered.connect(self.toggle_blocking_from_tray)
        tray_menu.addAction(self.toggle_action)

        tray_menu.addSeparator()

        # Quick stats
        self.stats_action = QAction("📊 Stats: Loading...", self)
        self.stats_action.setEnabled(False)
        tray_menu.addAction(self.stats_action)

        tray_menu.addSeparator()

        # Quit
        quit_action = QAction("⏻ Quit Focus Blocker", self)
        quit_action.triggered.connect(self.quit_application)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.setToolTip("Focus Blocker")

        # Double-click to show window
        self.tray_icon.activated.connect(self.on_tray_icon_activated)

        self.tray_icon.show()
        self.update_tray_menu()

    def update_tray_menu(self):
        """Update tray menu items based on current state"""
        if self.config_manager.config['blocking_enabled']:
            self.tray_status_action.setText("Status: 🎯 Focus Active")
            self.toggle_action.setText("💤 Disable Focus Mode")
        else:
            self.tray_status_action.setText("Status: 💤 Focus Inactive")
            self.toggle_action.setText("🔒 Enable Focus Mode")

        # Update stats
        blocked_sites = len(self.config_manager.config['blocked_websites'])
        blocked_apps = len(self.config_manager.config['blocked_apps'])
        pending_todos = len([t for t in self.config_manager.config['todos'] if not t['completed']])

        stats_text = f"📊 {blocked_sites} sites, {blocked_apps} apps | {pending_todos} tasks pending"
        self.stats_action.setText(stats_text)

    def on_tray_icon_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_and_raise()

    def show_and_raise(self):
        """Show window and bring to front"""
        self.show()
        self.raise_()
        self.activateWindow()

    def showEvent(self, event):
        """Handle window show event"""
        super().showEvent(event)
        # On macOS, show Dock icon when window is visible
        if sys.platform == 'darwin':
            try:
                import AppKit
                AppKit.NSApp.setActivationPolicy_(AppKit.NSApplicationActivationPolicyRegular)
            except:
                pass

    def hideEvent(self, event):
        """Handle window hide event"""
        super().hideEvent(event)
        # On macOS, hide Dock icon when window is hidden (menubar only)
        if sys.platform == 'darwin':
            try:
                import AppKit
                AppKit.NSApp.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)
            except:
                pass

    def toggle_blocking_from_tray(self):
        if self.config_manager.config['blocking_enabled']:
            self.disable_blocking()
        else:
            self.enable_blocking()

    def quit_application(self):
        self.app_blocker.stop_monitoring()
        QApplication.quit()

    def closeEvent(self, event):
        """Minimize to tray instead of closing"""
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "Focus Blocker",
            "Application minimized to tray",
            QSystemTrayIcon.Information,
            2000
        )


def main():
    # Check if running with appropriate privileges
    if os.geteuid() != 0 and sys.platform != 'win32':
        print("=" * 60)
        print("WARNING: This application requires root/admin privileges")
        print("to modify the hosts file.")
        print("=" * 60)
        print("\nPlease run with: sudo python3 main.py")
        print("\nOr run without sudo and you'll be prompted when needed.")
        print("=" * 60)
        print("\nStarting Focus Blocker in menubar...")

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # Keep running in menubar

    # On macOS, start as menubar-only app (no Dock icon)
    if sys.platform == 'darwin':
        try:
            import AppKit
            # NSApplicationActivationPolicyAccessory = menubar only, no Dock icon
            AppKit.NSApp.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)
        except:
            pass

    window = FocusBlockerApp()
    # Don't show window on startup - it will only show in menubar
    # User can open it from the menubar menu

    print("Focus Blocker is running in the menubar 🎯")
    print("Click the menubar icon to access the app")

    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
