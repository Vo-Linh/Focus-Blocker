# Focus Blocker

A macOS productivity application that helps you stay focused by blocking distracting websites and applications. When you try to access blocked content, it shows a reminder dialog with your to-do list, asking if you really need to check it.

## Features

- **Website Blocking**: Blocks websites by modifying the hosts file
- **Application Blocking**: Monitors and terminates blocked applications
- **Smart Reminders**: Shows a dialog with your to-do list when you try to access blocked content
- **To-Do List**: Built-in task manager to keep track of what you need to complete
- **System Tray**: Runs in the background with easy access from the menu bar
- **Easy Toggle**: Enable/disable blocking with one click

## Installation

### Prerequisites

- Python 3.7 or higher
- macOS (tested on macOS 10.14+)

### Setup

1. Navigate to the project directory:
```bash
cd /Users/linhvo/Downloads/block
```

2. Install required dependencies:
```bash
pip3 install -r requirements.txt
```

Or install packages individually:
```bash
pip3 install PyQt5 psutil
```

## Usage

### Running the Application

The application needs sudo privileges to modify the hosts file:

```bash
sudo python3 main.py
```

**Note**: You'll need to enter your password. This is required to modify the system hosts file for website blocking.

### How to Use

1. **Add Websites to Block**:
   - Go to the "Blocked Websites" tab
   - Enter the website domain (e.g., `facebook.com`, `instagram.com`)
   - Click "Add" or press Enter
   - The app will block both `www.` and non-`www.` versions

2. **Add Applications to Block**:
   - Go to the "Blocked Apps" tab
   - Enter the application name (e.g., `Slack`, `Firefox`, `Chrome`)
   - Click "Add"
   - The app will monitor and close these applications when blocking is enabled

3. **Manage Your To-Do List**:
   - Go to the "To-Do List" tab
   - Add tasks you need to complete
   - Click on a task to mark it as completed
   - Remove completed tasks with "Clear Completed"

4. **Enable Blocking**:
   - Check the "Enable Blocking" checkbox at the top
   - The status will show "🔒 Blocking Active"
   - Website blocking is immediate
   - Application monitoring starts in the background

5. **When You Try to Access Blocked Content**:
   - A dialog will appear asking "Do you really need to check this right now?"
   - Your to-do list will be displayed
   - Choose "Yes, I need to" to temporarily disable blocking
   - Choose "No, back to work" to stay focused

### System Tray

The application runs in the system tray. You can:
- Click the tray icon to access the menu
- "Show" - Open the main window
- "Toggle Blocking" - Quickly enable/disable blocking
- "Quit" - Exit the application

## Configuration

All settings are stored in `focus_config.json` in the same directory as the application. This file is created automatically and includes:
- Blocked websites list
- Blocked applications list
- To-do items
- Blocking state

## Common Website Examples

Here are some common distracting websites you might want to block:
- `facebook.com`
- `instagram.com`
- `twitter.com`
- `reddit.com`
- `youtube.com`
- `tiktok.com`
- `linkedin.com`

## Common Application Examples

Here are some common applications you might want to block:
- `Slack`
- `Discord`
- `Telegram`
- `WhatsApp`
- `Messages`
- `Mail`

## Troubleshooting

### Permission Denied Errors

If you see "Permission denied" errors:
- Make sure you're running the app with `sudo`
- On macOS, you may need to grant Terminal/iTerm full disk access in System Preferences > Security & Privacy > Privacy > Full Disk Access

### Websites Still Accessible

If blocked websites are still accessible:
- Make sure blocking is enabled (checkbox is checked)
- Try clearing your browser cache and DNS cache manually:
  ```bash
  sudo dscacheutil -flushcache
  sudo killall -HUP mDNSResponder
  ```
- Close and reopen your browser

### Application Keeps Restarting

Some applications may automatically restart:
- This is normal behavior for some system apps
- Consider blocking the website version instead
- Or disable auto-launch for that application in System Preferences

### GUI Doesn't Appear

If running with sudo causes GUI issues:
```bash
sudo -E python3 main.py
```

Or run without sudo and you'll be prompted for password when enabling blocking.

## Security Notes

- The application modifies your `/etc/hosts` file when blocking is enabled
- All changes are marked with `# BEGIN FOCUS BLOCKER` and `# END FOCUS BLOCKER` comments
- The app removes its entries from the hosts file when blocking is disabled
- Blocked applications are terminated using process signals (SIGTERM, then SIGKILL if needed)

## Uninstalling

To completely remove the application:

1. Disable blocking in the app
2. Close the application
3. Delete the project directory
4. Optionally, verify `/etc/hosts` no longer contains Focus Blocker entries:
   ```bash
   sudo nano /etc/hosts
   ```

## Tips for Maximum Productivity

1. **Set up blocking at the start of your work session**
2. **Add specific, actionable tasks to your to-do list**
3. **When the reminder appears, honestly evaluate if you need to check**
4. **Use the to-do list to break down large tasks**
5. **Review and update your blocked sites weekly**

## License

This project is open source and available for personal use.

## Contributing

Feel free to submit issues or pull requests if you find bugs or have feature suggestions.
