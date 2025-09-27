# Configuration Guide

## Overview

DLI-TEA uses a JSON-based configuration system that allows independent control of all 24 audio channels. Each channel can be configured with its own Icecast server settings, audio processing parameters, and enabled/disabled state.

## Configuration File Structure

The main configuration file is `config.json` in the project root:

```json
{
  "device": { ... },           // Device-specific settings
  "global_settings": { ... },  // Application-wide settings  
  "default_icecast": { ... },  // Default Icecast configuration
  "channels": [ ... ],         // Per-channel configurations (24 channels)
  "presets": { ... },         // Channel preset definitions
  "archive": { ... },         // Audio archiving settings
  "monitoring": { ... }       // Monitoring and logging settings
}
```

## Device Configuration

```json
{
  "device": {
    "name": "Digital Loggers Inc. 24-Channel Audio Recorder",
    "serial_number": "A10\\u001014A1",
    "vendor_id": "0x0403",
    "product_id": "0x6001", 
    "sample_rate": 8000,
    "bits_per_sample": 16,
    "total_channels": 24
  }
}
```

### Parameters
- `serial_number`: Device-specific serial (auto-detected, usually don't change)
- `sample_rate`: Audio sample rate in Hz (8000 for communications audio)
- `bits_per_sample`: Audio bit depth (16-bit recommended)
- `total_channels`: Number of audio channels (always 24 for DLI device)

## Global Settings

```json
{
  "global_settings": {
    "logging_level": "INFO",
    "chunk_size": 1024,
    "buffer_size": 100,
    "stream_timeout": 1000,
    "reconnect_attempts": 3,
    "reconnect_delay": 5
  }
}
```

### Parameters
- `logging_level`: Log verbosity (DEBUG, INFO, WARNING, ERROR)
- `chunk_size`: Audio processing chunk size in samples
- `buffer_size`: Internal buffer size for audio data
- `stream_timeout`: Network timeout in milliseconds
- `reconnect_attempts`: Number of reconnection attempts
- `reconnect_delay`: Delay between reconnection attempts in seconds

## Default Icecast Configuration

```json
{
  "default_icecast": {
    "server": "localhost",
    "port": 8000,
    "password": "hackme",
    "username": "source",
    "description": "Digital Loggers Communications Audio",
    "genre": "Communications",
    "public": false,
    "bitrate": 128,
    "format": "mp3",
    "encoding": "utf-8"
  }
}
```

### Parameters
- `server`: Icecast server hostname or IP address
- `port`: Icecast server port (typically 8000)
- `password`: Source password (set in icecast.xml)
- `username`: Source username (typically "source")
- `bitrate`: Audio bitrate in kbps (64, 128, 192, 256)
- `format`: Audio format (mp3, ogg, aac)
- `public`: Whether stream appears in Icecast directory

## Per-Channel Configuration

Each channel has independent configuration:

```json
{
  "channel_id": 0,
  "name": "Emergency Services",
  "description": "Emergency and public safety communications",
  "enabled": true,
  "icecast": {
    "server": "localhost",
    "port": 8000,
    "mount": "/emergency",
    "password": "hackme",
    "bitrate": 128,
    "title": "Emergency Services Audio",
    "description": "Emergency and public safety communications",
    "genre": "Emergency",
    "public": false
  },
  "audio": {
    "gain": 1.0,
    "mute": false,
    "high_pass_filter": true,
    "noise_gate": true
  }
}
```

### Channel Parameters

#### Basic Settings
- `channel_id`: Channel number (0-23)
- `name`: Descriptive channel name
- `description`: Detailed channel description
- `enabled`: Whether channel is active (true/false)

#### Icecast Settings
- `mount`: Icecast mount point (must start with "/")
- `title`: Stream title shown in players
- `genre`: Stream genre/category
- All other settings inherit from `default_icecast` if not specified

#### Audio Processing
- `gain`: Volume multiplier (1.0 = normal, 2.0 = double, 0.5 = half)
- `mute`: Mute channel output (true/false)
- `high_pass_filter`: Remove low-frequency noise (true/false)
- `noise_gate`: Suppress background noise (true/false)

## Channel Presets

Presets allow quick switching between channel configurations:

```json
{
  "presets": {
    "emergency_only": {
      "description": "Emergency services channels only",
      "channels": [0, 1, 2, 3]
    },
    "public_safety": {
      "description": "Public safety and emergency services",
      "channels": [0, 1, 2, 3, 4, 5, 8, 10, 11]
    },
    "transportation": {
      "description": "Transportation and logistics",
      "channels": [6, 7, 9, 12, 17, 18, 19]
    }
  }
}
```

### Using Presets

```bash
# Apply emergency-only preset
uv run python main_configurable.py --preset emergency_only

# List available presets
uv run python main_configurable.py --status

# Create custom preset by editing config.json
```

## Archive Configuration

```json
{
  "archive": {
    "enabled": true,
    "path": "/var/log/dli-audio",
    "format": "wav",
    "max_file_size_mb": 100,
    "rotation_hours": 24,
    "keep_days": 30,
    "compress": true
  }
}
```

### Parameters
- `enabled`: Enable audio archiving (true/false)
- `path`: Directory for archived audio files
- `format`: Archive format (wav, mp3, flac)
- `max_file_size_mb`: Maximum file size before rotation
- `rotation_hours`: Hours between file rotation
- `keep_days`: Days to retain archived files
- `compress`: Compress archived files (true/false)

## Monitoring Configuration

```json
{
  "monitoring": {
    "enabled": true,
    "stats_interval_seconds": 60,
    "log_channel_activity": true,
    "log_connection_status": true,
    "alert_on_disconnection": true,
    "metrics_port": 9090
  }
}
```

## Configuration Management

### Loading and Validation

```bash
# Validate configuration file
uv run python config_manager.py

# Check current settings
uv run python main_configurable.py --status
```

### Dynamic Updates

The configuration manager supports:
- Runtime preset switching
- Individual channel enable/disable
- Configuration validation
- Automatic backup of changes

### Configuration Examples

#### Single Channel Setup
```json
{
  "channels": [
    {
      "channel_id": 0,
      "name": "Main Channel",
      "enabled": true,
      "icecast": {
        "mount": "/main",
        "bitrate": 192
      }
    }
    // ... other channels with "enabled": false
  ]
}
```

#### Multi-Server Setup
```json
{
  "channels": [
    {
      "channel_id": 0,
      "icecast": {
        "server": "icecast1.example.com",
        "mount": "/emergency"
      }
    },
    {
      "channel_id": 1,
      "icecast": {
        "server": "icecast2.example.com", 
        "mount": "/police"
      }
    }
  ]
}
```

#### High-Quality Audio
```json
{
  "default_icecast": {
    "bitrate": 256,
    "format": "mp3"
  },
  "device": {
    "sample_rate": 16000,
    "bits_per_sample": 16
  }
}
```

## Best Practices

### Security
- Change default Icecast passwords
- Use strong passwords for production
- Limit public streams appropriately
- Consider SSL/TLS for remote streaming

### Performance
- Use appropriate bitrates for bandwidth
- Enable compression for archived files
- Monitor system resources
- Adjust buffer sizes for stability

### Reliability
- Configure multiple Icecast servers for redundancy
- Enable archiving for critical channels
- Set appropriate reconnection parameters
- Monitor connection status

### Organization
- Use descriptive channel names
- Group related channels in presets
- Document custom configurations
- Backup configuration files

## Troubleshooting Configuration

### Validation Errors
```bash
# Check configuration syntax
python -m json.tool config.json

# Validate with config manager
uv run python config_manager.py
```

### Common Issues
- **Invalid JSON**: Check for missing commas, quotes
- **Missing mount points**: Each channel needs unique mount
- **Duplicate channel IDs**: Each channel_id must be unique
- **Invalid presets**: Preset channels must exist in configuration

### Testing Changes
```bash
# Test configuration without starting streams
uv run python main_configurable.py --status --preset test_preset

# Validate specific settings
uv run python config_manager.py --validate
```

For more advanced configuration scenarios, see [ADVANCED.md](ADVANCED.md).
