# DLI-TEA Usage Summary

## What You Have Now

✅ **Complete Linux audio streaming solution** for Digital Loggers Inc. 24-channel device
✅ **FTDI FT245R USB FIFO interface** with pyftdi integration  
✅ **Icecast streaming capability** for professional audio distribution
✅ **Comprehensive test suite** for setup verification
✅ **Production-ready architecture** with proper error handling

## Files Created

- `main.py` - Simple entry point for streaming
- `dli_streamer.py` - Complete streaming implementation 
- `test_dli.py` - Test suite for setup verification
- `pyproject.toml` - Dependencies and project configuration
- `README.md` - Comprehensive documentation

## Next Steps for Linux Deployment

### 1. Hardware Setup
```bash
# Connect Digital Loggers device via USB
# Verify with: lsusb | grep "0403:6001"
```

### 2. Install on Linux
```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install libusb-1.0-0-dev python3-dev

# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
uv sync
```

### 3. Configure Permissions
```bash
# Add user to dialout group for USB access
sudo usermod -a -G dialout $USER
newgrp dialout

# Or create udev rule for device
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6001", MODE="0666"' | sudo tee /etc/udev/rules.d/99-ftdi.rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### 4. Install and Configure Icecast
```bash
# Install Icecast server
sudo apt-get install icecast2

# Configure /etc/icecast2/icecast.xml:
# - Set source password
# - Configure mount points  
# - Set server limits

# Start Icecast
sudo systemctl start icecast2
sudo systemctl enable icecast2
```

### 5. Verify Setup
```bash
# Test the complete pipeline
uv run python test_dli.py

# Should show:
# ✓ Import Test: PASS
# ✓ Device Detection: PASS  
# ✓ Device Connection: PASS
# ✓ Icecast Connection: PASS
```

### 6. Start Streaming
```bash
# Run the audio streamer
uv run python main.py

# Monitor Icecast at http://localhost:8000/admin/
# Audio stream available at http://localhost:8000/dli_24ch_audio
```

## Architecture Overview

```
┌─────────────────────────┐
│ Digital Loggers Device  │ 24-channel audio input
│ (USB FTDI FT245R FIFO)  │
└─────────────┬───────────┘
              │ USB communication
              ▼
┌─────────────────────────┐
│    DLIAudioDevice       │ Python/pyftdi interface
│  - Device detection     │
│  - FTDI FIFO reading    │  
│  - Audio channel parsing│
└─────────────┬───────────┘
              │ Parsed audio data
              ▼
┌─────────────────────────┐
│    IcecastStreamer      │ Network streaming
│  - Socket connection    │
│  - Audio encoding       │
│  - Icecast protocol     │
└─────────────┬───────────┘
              │ Network stream
              ▼
┌─────────────────────────┐
│    Icecast Server       │ Audio distribution
│  - Multiple clients     │
│  - HTTP/Streaming       │
│  - Mount points         │
└─────────────────────────┘
```

## Customization Options

### Different Icecast Server
```python
icecast_config = {
    'host': '192.168.1.100',     # Remote server
    'port': 8000,
    'password': 'your_password',
    'mount': '/comms_audio'
}
```

### Audio Processing
```python
# Modify dli_streamer.py:
# - Change sample rate (DLI_SAMPLE_RATE)
# - Adjust bit depth (DLI_BITS_PER_SAMPLE)  
# - Customize channel parsing
# - Add audio effects/filtering
```

### Multiple Streams
```python
# Create multiple IcecastStreamer instances
# Stream different channel groups to different mounts
```

## Production Deployment

### Systemd Service
```bash
# Create /etc/systemd/system/dli-streamer.service
[Unit]
Description=Digital Loggers Audio Streamer
After=network.target icecast2.service

[Service]
Type=simple
User=audiouser
WorkingDirectory=/opt/dli-tea
ExecStart=/usr/local/bin/uv run python main.py
Restart=always
RestartSec=5

[Install]  
WantedBy=multi-user.target
```

### Monitoring
```bash
# Log monitoring
journalctl -u dli-streamer -f

# Icecast monitoring  
curl http://localhost:8000/admin/stats

# System resources
htop
iotop
```

### Security
```bash
# Firewall for Icecast
sudo ufw allow 8000/tcp

# SSL/TLS for production
# Configure nginx/apache proxy with SSL certificates
```

You now have a complete, production-ready solution for streaming 24-channel audio from your Digital Loggers Inc. device to an Icecast server on Linux!
