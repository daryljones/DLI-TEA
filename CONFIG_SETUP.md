# Configuration Setup Instructions

## Quick Setup

1. **Copy the example configuration:**
   ```bash
   cp config.json.example config.json
   ```

2. **Edit your configuration:**
   ```bash
   # Open config.json in your preferred editor
   nano config.json
   # or
   code config.json
   ```

3. **Update the following fields:**

### Required Changes

#### Device Configuration
```json
"device": {
  "serial_number": "YOUR_DEVICE_SERIAL"  // Replace with your DLI device serial (e.g., "FTWIQIS4")
}
```

#### Icecast Server Settings
```json
"default_icecast": {
  "server": "your-icecast-server.com",     // Your Icecast server hostname/IP
  "password": "YOUR_ICECAST_PASSWORD"      // Your Icecast source password
}
```

```json
"icecast": {
  "server": "localhost",                   // For local testing, or your server
  "password": "YOUR_ICECAST_PASSWORD"      // Your Icecast source password
}
```

#### Channel Configurations
```json
"channels": [
  {
    "icecast": {
      "server": "your-icecast-server.com",
      "password": "YOUR_ICECAST_PASSWORD"
    }
  }
]
```

### Security Notes

- **config.json is in .gitignore** - Your actual configuration with passwords will not be committed to git
- **config.json.example** - Template file with redacted credentials (safe to commit)
- **Never commit real passwords** - Always use the example file for documentation

### Getting Your Device Serial Number

```bash
# Method 1: Check USB devices
lsusb -v | grep -A 10 -B 10 "0403:6010"

# Method 2: Use pyftdi
uv run python -c "
from pyftdi.ftdi import Ftdi
devices = Ftdi.list_devices()
for device in devices:
    print(f'Device: {device}')
"

# Method 3: Check current config (if device is working)
uv run python -c "
import json
with open('config.json', 'r') as f:
    config = json.load(f)
print(f'Serial: {config[\"device\"][\"serial_number\"]}')
"
```

### Icecast Server Setup

If you need to set up a local Icecast server for testing:

```bash
# Ubuntu/Debian
sudo apt-get install icecast2

# Configure Icecast
sudo nano /etc/icecast2/icecast.xml

# Start Icecast
sudo systemctl start icecast2

# Default URL: http://localhost:8000/
```

### Testing Your Configuration

```bash
# Test device connection
uv run python test_16ch_config.py

# Test streaming (brief)
timeout 10s uv run python dli_enhanced_streamer.py

# Verify configuration loading
uv run python -c "
import json
with open('config.json', 'r') as f:
    config = json.load(f)
print('✅ Configuration loaded successfully')
print(f'Device: {config[\"device\"][\"name\"]}')
print(f'Channels: {config[\"device\"][\"total_channels\"]}')
print(f'Icecast Server: {config[\"icecast\"][\"server\"]}')
"
```

### Common Configuration Options

#### Enable/Disable LCD Control
```json
"global_settings": {
  "enable_lcd_control": false  // Set to false to avoid timeout issues
}
```

#### Audio Quality Settings
```json
"audio_format": {
  "output_format": "mp3",      // mp3, wav, ogg, flac
  "sample_rate": 8000,         // 8000, 16000, 22050, 44100
  "quality": "standard"        // low, standard, high, best
}
```

#### Logging Level
```json
"global_settings": {
  "logging_level": "INFO"      // DEBUG, INFO, WARNING, ERROR
}
```

### Troubleshooting

- **"Device not found"**: Check serial_number in config.json
- **"Icecast connection failed"**: Verify server/password in config.json  
- **"Configuration error"**: Validate JSON syntax with `python -m json.tool config.json`