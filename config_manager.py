import json
import os

class ConfigManager:
    def __init__(self, config_file='focus_config.json'):
        self.config_file = config_file
        self.config = self.load_config()

    def load_config(self):
        """Load configuration from JSON file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                return self.get_default_config()
        return self.get_default_config()

    def get_default_config(self):
        """Return default configuration"""
        return {
            'blocked_websites': [],
            'blocked_apps': [],
            'todos': [],
            'blocking_enabled': False,
            'reminder_message': 'Do you really need to check this right now?'
        }

    def save_config(self):
        """Save configuration to JSON file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)

    def add_blocked_website(self, website):
        """Add website to block list"""
        website = website.strip().lower()
        if website and website not in self.config['blocked_websites']:
            self.config['blocked_websites'].append(website)
            self.save_config()
            return True
        return False

    def remove_blocked_website(self, website):
        """Remove website from block list"""
        if website in self.config['blocked_websites']:
            self.config['blocked_websites'].remove(website)
            self.save_config()
            return True
        return False

    def add_blocked_app(self, app):
        """Add application to block list"""
        app = app.strip()
        if app and app not in self.config['blocked_apps']:
            self.config['blocked_apps'].append(app)
            self.save_config()
            return True
        return False

    def remove_blocked_app(self, app):
        """Remove application from block list"""
        if app in self.config['blocked_apps']:
            self.config['blocked_apps'].remove(app)
            self.save_config()
            return True
        return False

    def add_todo(self, todo_text):
        """Add todo item"""
        if todo_text.strip():
            todo = {
                'text': todo_text.strip(),
                'completed': False
            }
            self.config['todos'].append(todo)
            self.save_config()
            return True
        return False

    def remove_todo(self, index):
        """Remove todo item by index"""
        if 0 <= index < len(self.config['todos']):
            self.config['todos'].pop(index)
            self.save_config()
            return True
        return False

    def toggle_todo(self, index):
        """Toggle todo completion status"""
        if 0 <= index < len(self.config['todos']):
            self.config['todos'][index]['completed'] = not self.config['todos'][index]['completed']
            self.save_config()
            return True
        return False

    def set_blocking_enabled(self, enabled):
        """Enable or disable blocking"""
        self.config['blocking_enabled'] = enabled
        self.save_config()
