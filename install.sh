#!/bin/bash

# Focus Blocker Installation Script for macOS

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║           Focus Blocker - Installation Script            ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Installation directory
INSTALL_DIR="$HOME/.focus-blocker"
BIN_DIR="$HOME/.local/bin"

echo "This script will install Focus Blocker to: $INSTALL_DIR"
echo ""

# Check if Python 3 is installed
echo "Checking dependencies..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed.${NC}"
    echo "Please install Python 3 from https://www.python.org/"
    exit 1
fi
echo -e "${GREEN}✓ Python 3 found${NC}"

# Check pip3
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}Error: pip3 is not installed.${NC}"
    echo "Please install pip3"
    exit 1
fi
echo -e "${GREEN}✓ pip3 found${NC}"

# Create installation directory
echo ""
echo "Creating installation directory..."
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# Copy files
echo "Copying files..."
cp main.py "$INSTALL_DIR/"
cp config_manager.py "$INSTALL_DIR/"
cp hosts_blocker.py "$INSTALL_DIR/"
cp app_blocker.py "$INSTALL_DIR/"
cp requirements.txt "$INSTALL_DIR/"

echo -e "${GREEN}✓ Files copied${NC}"

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip3 install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi

# Create launcher script
echo ""
echo "Creating launcher script..."
cat > "$BIN_DIR/focus-blocker" << 'EOF'
#!/bin/bash

# Focus Blocker Launcher
INSTALL_DIR="$HOME/.focus-blocker"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Focus Blocker requires sudo privileges to modify the hosts file."
    echo "Relaunching with sudo..."
    echo ""
    sudo python3 "$INSTALL_DIR/main.py"
else
    python3 "$INSTALL_DIR/main.py"
fi
EOF

chmod +x "$BIN_DIR/focus-blocker"
echo -e "${GREEN}✓ Launcher created${NC}"

# Create LaunchAgent for startup
echo ""
read -p "Would you like Focus Blocker to start automatically at login? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"
    mkdir -p "$LAUNCH_AGENTS_DIR"

    cat > "$LAUNCH_AGENTS_DIR/com.focusblocker.app.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.focusblocker.app</string>
    <key>ProgramArguments</key>
    <array>
        <string>$BIN_DIR/focus-blocker</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
    <key>StandardOutPath</key>
    <string>$HOME/Library/Logs/focus-blocker.log</string>
    <key>StandardErrorPath</key>
    <string>$HOME/Library/Logs/focus-blocker-error.log</string>
</dict>
</plist>
EOF

    echo -e "${GREEN}✓ LaunchAgent created${NC}"
    echo -e "${YELLOW}Note: The app will start at next login.${NC}"
fi

# Add to PATH if needed
echo ""
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo -e "${YELLOW}Adding $BIN_DIR to your PATH...${NC}"

    # Detect shell
    if [ -n "$ZSH_VERSION" ]; then
        SHELL_RC="$HOME/.zshrc"
    elif [ -n "$BASH_VERSION" ]; then
        SHELL_RC="$HOME/.bash_profile"
    else
        SHELL_RC="$HOME/.profile"
    fi

    echo "" >> "$SHELL_RC"
    echo "# Added by Focus Blocker installer" >> "$SHELL_RC"
    echo "export PATH=\"\$PATH:$BIN_DIR\"" >> "$SHELL_RC"

    echo -e "${GREEN}✓ PATH updated in $SHELL_RC${NC}"
    echo -e "${YELLOW}Please restart your terminal or run: source $SHELL_RC${NC}"
fi

echo ""
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║             Installation Complete! 🎉                    ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""
echo "To start Focus Blocker, run:"
echo -e "${GREEN}  focus-blocker${NC}"
echo ""
echo "Or if PATH is not updated yet:"
echo -e "${GREEN}  $BIN_DIR/focus-blocker${NC}"
echo ""
echo "The application will appear in your macOS menubar."
echo ""
echo "Need help? Check the README.md file."
echo ""
