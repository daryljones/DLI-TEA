# Installation Guide

## System Requirements

- **Operating System**: Linux (Ubuntu 20.04+, Debian 10+, CentOS 8+)
- **Python**: 3.11 or higher
- **Hardware**: Digital Loggers Inc. 24-channel device with FTDI FT245R interface
- **USB**: USB 2.0/3.0 port
- **Memory**: 512MB RAM minimum, 1GB recommended
- **Storage**: 100MB free space

## Step 1: System Dependencies

### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y \
    libusb-1.0-0-dev \
    python3-dev \
    python3-pip \
    icecast2 \
    curl \
    git
```

### CentOS/RHEL/Fedora
```bash
sudo dnf install -y \
    libusb1-devel \
    python3-devel \
    python3-pip \
    icecast \
    curl \
    git
```

## Step 2: uv Package Manager

```bash
# Install uv (modern Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Reload shell or source profile
source ~/.bashrc
# or
source ~/.zshrc
```

## Step 3: Project Installation

```bash
# Clone repository
git clone <repository-url> DLI-TEA
cd DLI-TEA

# Install Python dependencies
uv sync

# Verify installation
uv run python --version
uv run python -c "import pyftdi, pyusb; print('Dependencies OK')"
```

## Step 4: Device Permissions

### Option A: User Groups (Recommended)
```bash
# Add user to dialout group for USB device access
sudo usermod -a -G dialout $USER

# Apply group changes
newgrp dialout
# or logout/login
```

### Option B: udev Rules (Alternative)
```bash
# Create udev rule for FTDI devices
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6001", MODE="0666", GROUP="dialout"' | \
sudo tee /etc/udev/rules.d/99-ftdi-dli.rules

# Reload udev rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## Step 5: Icecast Server Setup

### Basic Configuration
```bash
# Backup original config
sudo cp /etc/icecast2/icecast.xml /etc/icecast2/icecast.xml.backup

# Edit configuration
sudo nano /etc/icecast2/icecast.xml
```

### Key Settings to Modify
```xml
<icecast>
    <limits>
        <clients>100</clients>
        <sources>50</sources>          <!-- Allow multiple sources -->
        <queue-size>524288</queue-size>
        <client-timeout>30</client-timeout>
        <header-timeout>15</header-timeout>
        <source-timeout>10</source-timeout>
    </limits>

    <authentication>
        <source-password>hackme</source-password>  <!-- Change this! -->
        <relay-password>hackme</relay-password>
        <admin-user>admin</admin-user>
        <admin-password>hackme</admin-password>   <!-- Change this! -->
    </authentication>

    <hostname>localhost</hostname>
    <listen-socket>
        <port>8000</port>
    </listen-socket>
</icecast>
```

### Start Icecast
```bash
# Enable and start Icecast
sudo systemctl enable icecast2
sudo systemctl start icecast2

# Verify status
sudo systemctl status icecast2

# Check web interface
curl http://localhost:8000/
```

## Step 6: Firewall Configuration

```bash
# Allow Icecast port (if firewall is enabled)
sudo ufw allow 8000/tcp

# Or for specific interfaces
sudo ufw allow in on eth0 to any port 8000
```

## Step 7: Verification

```bash
# Connect Digital Loggers device via USB

# Check device detection
lsusb | grep "0403:6001"
# Should show: Bus XXX Device XXX: ID 0403:6001 Future Technology Devices International, Ltd FT232 Serial (UART) IC

# Run test suite
cd DLI-TEA
uv run python tests/test_dli.py

# Expected output:
# ✓ Import Test: PASS
# ✓ Device Detection: PASS  
# ✓ Device Connection: PASS
# ✓ Icecast Connection: PASS
```

## Step 8: Configuration

```bash
# Check default configuration
uv run python main_configurable.py --status

# Edit configuration if needed
nano config.json

# Validate configuration
uv run python config_manager.py
```

## Troubleshooting

### Device Not Found
```bash
# Check USB devices
lsusb -v | grep -A 10 -B 10 "0403:6001"

# Check permissions
ls -la /dev/bus/usb/*/
groups $USER | grep dialout
```

### Permission Denied
```bash
# Re-add user to dialout group
sudo usermod -a -G dialout $USER
newgrp dialout

# Check udev rules
cat /etc/udev/rules.d/99-ftdi-dli.rules
```

### Icecast Issues
```bash
# Check Icecast logs
sudo journalctl -u icecast2 -f

# Test configuration
sudo icecast2 -c /etc/icecast2/icecast.xml

# Check port binding
sudo netstat -tlnp | grep :8000
```

### Python Import Errors
```bash
# Reinstall dependencies
uv sync --reinstall

# Check Python path
uv run python -c "import sys; print(sys.path)"

# Verify specific imports
uv run python -c "import pyftdi; print(pyftdi.__version__)"
uv run python -c "import pyusb; print(pyusb.__version__)"
```

## Production Deployment

For production environments, see [DEPLOYMENT.md](DEPLOYMENT.md) for:
- Systemd service configuration
- Security hardening
- Monitoring setup
- Performance tuning
- SSL/TLS configuration

## Next Steps

1. **Test Setup**: Run `uv run python tests/test_dli.py`
2. **Configure Channels**: Edit `config.json` for your needs
3. **Start Streaming**: Run `uv run python main_configurable.py`
4. **Monitor**: Check Icecast web interface at `http://localhost:8000/`

Installation complete! 🎉
