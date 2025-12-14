# Focus Blocker - Quick Start Guide

## 🚀 Getting Started

### First Run

1. **Start the application:**
   ```bash
   sudo python3 main.py
   ```

   You need `sudo` to modify the system hosts file.

2. **Look for the menubar icon:**
   - A 🎯 icon will appear in your macOS menubar (top-right)
   - The main window will open automatically

### Basic Workflow

#### 1. **Add Distracting Sites**
   - Go to the "🌐 Websites" tab
   - Type a website like `facebook.com`
   - Click "➕ Add" or press Enter
   - Repeat for other sites: `instagram.com`, `twitter.com`, `reddit.com`, etc.

#### 2. **Add Distracting Apps**
   - Go to the "💻 Apps" tab
   - Type app names like `Slack`, `Discord`, `Telegram`
   - Click "➕ Add"

#### 3. **Create Your To-Do List**
   - Go to the "✅ To-Do" tab
   - Add tasks you need to complete
   - Example: "Finish quarterly report", "Review code changes"
   - Click on tasks to mark them as completed

#### 4. **Enable Focus Mode**
   - Check the "Enable Focus Mode" checkbox at the top
   - Status will change to "🎯 Focus Active"
   - All blocked websites will now redirect to localhost
   - Blocked apps will be terminated if launched

### What Happens When You Try to Access Blocked Content

1. **Blocked Website:**
   - Browser shows "Can't connect" or similar error
   - The site is blocked at the hosts file level

2. **Blocked App:**
   - App launches briefly then closes
   - A dialog appears asking: "Do you really need to check this right now?"
   - Your to-do list is displayed
   - Options:
     - "← Back to Work" - Stay focused
     - "I Really Need This →" - Temporarily disable blocking

### Menubar Features

Click the 🎯 icon in the menubar to access:
- **Status** - See if Focus Mode is active
- **Open Focus Blocker** - Show main window
- **Enable/Disable Focus Mode** - Quick toggle
- **Stats** - See blocked sites/apps and pending tasks
- **Quit** - Exit the application

### Tips for Maximum Productivity

✅ **Start your day by enabling Focus Mode**
   - Plan your work in the to-do list first

✅ **Be honest with yourself**
   - When the reminder appears, really think: "Do I need this now?"

✅ **Block smartly**
   - Block the sites you check compulsively, not everything

✅ **Update your to-do list**
   - Keep it current with 3-5 important tasks

✅ **Schedule breaks**
   - Disable Focus Mode during scheduled breaks
   - Check social media guilt-free during breaks

### Common Use Cases

#### Deep Work Session
```
1. Add all distracting sites and apps
2. Create to-do list with session goals
3. Enable Focus Mode
4. Close the main window (runs in menubar)
5. Work for 2-4 hours
6. Disable Focus Mode during break
```

#### Daily Routine
```
Morning:
- Review and update to-do list
- Enable Focus Mode

Lunch Break:
- Disable Focus Mode
- Check social media freely

Afternoon:
- Re-enable Focus Mode
- Complete remaining tasks

End of Day:
- Disable Focus Mode
- Review completed tasks
```

### Keyboard Shortcuts

- **Enter** - Add item (in any input field)
- **Click on to-do** - Toggle completion

### Troubleshooting

**Site still accessible?**
- Make sure Focus Mode is enabled (checkbox checked)
- Try clearing browser cache
- Close and reopen browser

**App keeps reopening?**
- Some system apps auto-restart
- Consider blocking the website version instead

**Permission errors?**
- Make sure you're running with `sudo`
- Check System Preferences > Security & Privacy

**GUI doesn't appear?**
- Try: `sudo -E python3 main.py`

### Uninstalling

1. Disable Focus Mode in the app
2. Quit the application
3. Delete the installation directory
4. (Optional) Check `/etc/hosts` to verify removal:
   ```bash
   sudo nano /etc/hosts
   ```
   Look for "BEGIN FOCUS BLOCKER" section - should be gone

## Need More Help?

- Check `README.md` for detailed documentation
- Report issues on GitHub

---

**Ready to boost your productivity? Let's focus! 🎯**
