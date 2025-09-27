# DLI-TEA: Digital Loggers Inc. 16-Channel Audio Streamer

A Python application for streaming 16-channel communications audio from Digital Loggers Inc. devices to Icecast servers on Linux.

Information about the Digital Loggers Inc. device is available at https://dlidirect.com/products/16-channel-usb-call-logger. It is an excellent product. If this software doesn't work properly, it is not the fault of the DLI product.

## 🎯 Overview

DLI-TEA interfaces with Digital Loggers Inc. 16-channel audio recording devices to provide real-time streaming to Icecast servers. Perfect for emergency services, public safety communications, and professional audio monitoring.

## 🔧 Hardware Requirements

- **Device**: Digital Loggers Inc. 16-channel communications audio recorder
- **Controller**: XILINX XC95144 CPLD with 16x WM8510G Audio Codecs
- **USB Interface**: FTDI FT2232H Dual Channel (VID: 0403, PID: 6010)
- **Serial Number**: FTWIQIS4 (device-specific)
- **Platform**: Linux (tested on Ubuntu 20.04+) and macOS
- **USB**: USB 2.0/3.0 port for device connection

## ✨ Features

- **16-Channel Audio Streaming**: Real-time streaming of all 16 audio channels (16x WM8510G codecs)
- **Sample Rate**: 3049 Hz per channel with 16-bit depth
- **WAV Recording**: Simultaneous streaming and multi-channel WAV file recording
- **LCD Status Monitoring**: Enhanced terminal-based status monitoring (LCD protocol proprietary)
- **Configuration-Driven**: JSON-based device and streaming configuration
- **Icecast Integration**: Professional streaming server integration
- **Production Ready**: Robust error handling, logging, and graceful LCD timeout handling
- **FTDI Interface**: High-speed USB data transfer via pyftdi (FT2232H)
- **Hardware Verified**: Configuration based on actual hardware disassembly and analysis

## 🚀 Quick Start

### Prerequisites

```bash
# Linux (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install libusb-1.0-0-dev python3-dev icecast2

# Audio format conversion dependencies
sudo apt-get install ffmpeg lame

# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Note**: FFmpeg and LAME are required for audio format conversion (MP3, OGG, etc.)

### Installation

```bash
# Clone and setup
git clone <repository-url>
cd DLI-TEA
uv sync

# Configure your device and Icecast settings
cp config.json.example config.json
# Edit config.json with your device serial and Icecast credentials
# See CONFIG_SETUP.md for detailed instructions
```

### Basic Usage

```bash
# Test 16-channel configuration
uv run python test_16ch_config.py

# Enhanced streaming with status monitoring
uv run python dli_enhanced_streamer.py

# Streaming with WAV recording
uv run python dli_streamer_with_recording.py

# Production streaming
uv run python dli_production_streamer.py

# Record 16-channel sample
uv run python record_16ch_sample.py

# Test LCD functionality (timeouts expected)
uv run python test_lcd_display.py
```

## 📁 Project Structure

```
DLI-TEA/
├── dli_streamer.py              # Core 16-channel device interface
├── dli_enhanced_streamer.py     # Enhanced streaming with status monitoring
├── dli_streamer_with_recording.py # Streaming + WAV recording
├── dli_production_streamer.py   # Production-ready streamer
├── dli_status_monitor.py        # Real-time status monitoring
├── dli_lcd_controller.py        # LCD control framework (protocol unknown)
├── dli_lcd_research.py          # LCD protocol analysis
├── config.json                  # 16-channel device configuration (not in git)
├── config.json.example          # Template configuration (safe to commit)
├── CONFIG_SETUP.md              # Configuration setup instructions
├── test_16ch_config.py          # 16-channel configuration test
├── test_lcd_display.py          # LCD functionality test
├── record_16ch_sample.py        # 16-channel sample recording
├── dli_16ch_hardware_verified.wav # Verified 16-channel sample
├── recordings/                  # Output WAV files directory
├── docs/                        # Documentation
└── examples/                    # Usage examples
```

## ⚙️ Configuration

### Device Configuration (config.json)

The 16-channel DLI device configuration:

```json
{
  "device": {
    "name": "Digital Loggers Inc. 16-Channel Audio Recorder",
    "serial_number": "FTWIQIS4",
    "vendor_id": "0x0403",
    "product_id": "0x6010",
    "description": "FT2232H Dual Channel - 16x WM8510G Codecs",
    "sample_rate": 3049,
    "bits_per_sample": 16,
    "total_channels": 16
  },
  "global_settings": {
    "enable_lcd_control": false,
    "logging_level": "INFO",
    "chunk_size": 2048,
    "buffer_size": 65536
  },
  "icecast": {
    "server": "localhost",
    "port": 8000,
    "password": "hackme",
    "mount": "/dli_audio.mp3"
  }
}
```

### Hardware Specifications

#### Audio Codec Details
- **Controller**: XILINX XC95144 CPLD (main controller)
- **Audio Codecs**: 16x WM8510G (Wolfson/Cirrus Logic)
- **Channel Count**: 16 (one codec per channel)
- **Sample Rate**: 3049 Hz per channel
- **Bit Depth**: 16-bit
- **Interface**: FTDI FT2232H (dual channel USB)

#### Device Identification
- **USB VID:PID**: 0403:6010 (FTDI FT2232H)
- **Serial Number**: FTWIQIS4
- **Description**: "USB <-> Serial Converter"

#### LCD Display Status

**Hardware Limitation:**
- **Front Panel LCD**: Shows "Waiting for PC" (proprietary protocol)
- **Protocol**: DLI-specific commands (documentation not available)
- **Timeout Behavior**: Standard LCD commands result in USB timeouts
- **Solution**: Enhanced terminal-based status monitoring

**Status Monitoring Features:**
```
🎧 DLI DEVICE STATUS MONITOR
=====================================
🔌 Device Status: CONNECTED (2m 45s)
🎵 Streaming Status: ACTIVE (2m 30s)
📊 Active Channels: 16/16
📈 Total Samples: 487,235
⚡ Data Flow: 🟢 LIVE  
💚 Device Health: 🟢 EXCELLENT
```

### Available Streaming Options

- **Enhanced Streaming**: `dli_enhanced_streamer.py` - Real-time status monitoring
- **Recording Mode**: `dli_streamer_with_recording.py` - Stream + WAV recording
- **Production Mode**: `dli_production_streamer.py` - Production-ready operation
- **Sample Recording**: `record_16ch_sample.py` - Create 16-channel WAV samples

## 🔧 Advanced Usage

### Device Connection Testing

```bash
# Check FTDI device detection
uv run python -c "
from pyftdi.ftdi import Ftdi
devices = Ftdi.list_devices()
print('Available FTDI devices:')
for device in devices:
    print(f'  {device}')
"

# Test 16-channel configuration
uv run python test_16ch_config.py

# Verify hardware with sample recording
uv run python record_16ch_sample.py
```

### LCD Control Configuration

```bash
# Disable LCD initialization (recommended)
# In config.json:
"global_settings": {
  "enable_lcd_control": false
}

# Enable LCD attempts (will timeout with proprietary protocol)
"global_settings": {
  "enable_lcd_control": true
}
```

### Production Deployment

```bash
# Create systemd service
sudo cp scripts/dli-streamer.service /etc/systemd/system/
sudo systemctl enable dli-streamer
sudo systemctl start dli-streamer

# Monitor logs
journalctl -u dli-streamer -f
```

## 🧪 Testing

```bash
# Test 16-channel device configuration
uv run python test_16ch_config.py

# Test LCD timeout handling
uv run python test_lcd_graceful.py

# Verify LCD is disabled
uv run python test_lcd_disabled.py

# Record verification sample
uv run python record_16ch_sample.py

# Test enhanced streaming
uv run python dli_enhanced_streamer.py
```

## 📊 Architecture

```
┌─────────────────────────┐
│ Digital Loggers Device  │ ← 16-channel audio input
│ XILINX XC95144 + 16x    │ ← CPLD + WM8510G codecs
│ WM8510G Audio Codecs    │
│ (FTDI FT2232H USB)      │
└─────────────┬───────────┘
              │ USB data stream (3049Hz × 16ch)
              ▼
┌─────────────────────────┐
│   DLIAudioDevice        │ ← pyftdi interface
│ • FTDI FT2232H comm     │
│ • Device detection      │  
│ • 16-channel parsing    │
│ • Sample rate: 3049Hz   │
└─────────────┬───────────┘
              │ 16-channel audio data
              ▼
┌─────────────────────────┐
│  Enhanced Streaming     │ ← Status monitoring
│ • Real-time monitoring  │
│ • WAV recording         │
│ • Terminal status       │
│ • LCD timeout handling  │
└─────────────┬───────────┘
              │ Processed streams
              ▼
┌─────────────────────────┐
│  Icecast Integration    │ ← Audio distribution
│ • MP3 streaming         │
│ • Multi-channel WAV     │
│ • Status monitoring     │
└─────────────────────────┘
```

## 🎯 Audio Quality & Troubleshooting

### Pulsing Noise Fix

DLI-TEA includes advanced audio processing to eliminate pulsing noise and artifacts:

- **Consistent Chunking**: Fixed 800-sample chunks (~100ms) for stable encoding
- **DC Offset Removal**: Eliminates low-frequency pulsing from DC bias
- **Soft Clipping**: Prevents harsh digital artifacts from audio peaks
- **Smooth Streaming**: Thread-safe buffering with consistent timing
- **Optimized Encoding**: Efficient MP3/audio format conversion

### Diagnostic Tools

```bash
# Test audio format conversion quality
uv run python test_audio_formats.py

# Diagnose audio quality issues
uv run python diagnose_audio.py

# Verify pulsing noise fixes
uv run python test_pulsing_fix.py
```

### Common Audio Issues

| Issue | Cause | Solution |
|-------|--------|----------|
| Pulsing noise | Inconsistent chunks, DC offset | Use smooth streaming (automatic) |
| Clipping artifacts | Audio levels too high | Enable soft clipping in config |
| Low volume | Gain settings | Adjust `audio.gain` in config.json |
| Format errors | Codec issues | Check FFmpeg/LAME installation |

### Audio Configuration Tips

```json
{
  "audio_format": {
    "output_format": "mp3",    // Use mp3 for best compatibility
    "quality": "high",         // Use high for clear audio
    "sample_rate": 8000,       // Match DLI device rate
    "channels": 1              // Communications audio is mono
  },
  "audio": {
    "gain": 1.0,              // 1.0 = no change, >1.0 = boost
    "high_pass_filter": true, // Remove low frequency noise
    "noise_gate": true        // Reduce background noise
  }
}
```

## � Hardware Analysis

### Physical Disassembly Results

Based on hardware disassembly, the DLI device contains:

- **1x XILINX XC95144 TQ100AEM0017**: CPLD controller chip
- **16x WM8510G Audio Codecs**: Wolfson/Cirrus Logic audio ICs
- **FTDI FT2232H Interface**: Dual-channel USB-to-serial converter
- **Configuration**: One audio codec per channel = 16 total channels

### Hardware Verification

```bash
# Verify 16-channel configuration
uv run python test_16ch_config.py

# Record hardware-verified 16-channel sample
uv run python record_16ch_sample.py

# Check generated WAV file
file dli_16ch_hardware_verified.wav
# Output: WAVE audio, Microsoft PCM, 16 bit, 16 channels 3049 Hz
```

## �🛠️ Development

```bash
# Install development dependencies
uv sync --dev

# Test device connection
uv run python test_16ch_config.py

# Test streaming functionality
uv run python dli_enhanced_streamer.py
```

## 📝 Dependencies

### Core Dependencies
- `pyftdi>=0.54.0` - FTDI device communication
- `pyusb>=1.2.1` - USB device interface

### System Dependencies
- `libusb-1.0-0-dev` - USB library
- `icecast2` - Streaming server
- `python3-dev` - Python development headers

## 🔧 Troubleshooting

### Device Not Found
```bash
# Check USB connection (correct VID:PID for FT2232H)
lsusb | grep "0403:6010"

# Check for specific serial number
lsusb -v | grep -A 10 -B 10 "FTWIQIS4"

# Test FTDI device detection
uv run python -c "from pyftdi.ftdi import Ftdi; print(Ftdi.list_devices())"

# Check permissions
groups | grep dialout

# Reset USB
sudo udevadm control --reload-rules
```

### Icecast Connection Issues
```bash
# Check Icecast status
sudo systemctl status icecast2

# Test connection
curl http://localhost:8000/admin/

# Check mount limits in /etc/icecast2/icecast.xml
```

### LCD Display Issues
```bash
# LCD shows "Waiting for PC" - this is normal
# The device uses proprietary LCD protocol

# Disable LCD timeout attempts
# Set "enable_lcd_control": false in config.json

# Test that LCD timeouts are handled gracefully
uv run python test_lcd_graceful.py

# Use terminal status monitoring instead
uv run python dli_enhanced_streamer.py
```

## 📄 License

This project is open source. See LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Run tests: `uv run pytest`
4. Submit a pull request

---

**Professional Communications Audio Streaming Solution**


