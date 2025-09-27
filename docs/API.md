# API Reference

## Core Classes

### DLIAudioDevice

Main interface for Digital Loggers Inc. device communication.

```python
from dli_streamer import DLIAudioDevice

device = DLIAudioDevice()
```

#### Methods

##### `find_device()`
Discovers and returns Digital Loggers device information.

```python
device_info = device.find_device()
# Returns: dict with vendor_id, product_id, serial_number, etc.
```

**Returns:**
- `dict`: Device information or `None` if not found

**Example:**
```python
info = device.find_device()
if info:
    print(f"Found device: {info['manufacturer']} {info['product']}")
    print(f"Serial: {info['serial_number']}")
```

##### `connect(serial_number=None)`
Establishes connection to the device.

```python
success = device.connect()
# or with specific serial
success = device.connect("A1014A1")
```

**Parameters:**
- `serial_number` (str, optional): Specific device serial number

**Returns:**
- `bool`: True if connection successful

**Raises:**
- `ConnectionError`: If device not found or connection fails

##### `disconnect()`
Closes device connection and cleans up resources.

```python
device.disconnect()
```

##### `start_streaming()`
Begins audio data streaming from device.

```python
device.start_streaming()
```

**Raises:**
- `RuntimeError`: If device not connected or streaming already active

##### `stop_streaming()`
Stops audio data streaming.

```python
device.stop_streaming()
```

##### `read_audio_data(timeout=1000)`
Reads raw audio data from device.

```python
data = device.read_audio_data(timeout=500)
```

**Parameters:**
- `timeout` (int): Read timeout in milliseconds

**Returns:**
- `bytes`: Raw audio data

**Raises:**
- `TimeoutError`: If no data available within timeout
- `IOError`: If device communication error

##### `parse_channels(data)`
Parses raw data into individual channel audio.

```python
channels = device.parse_channels(data)
```

**Parameters:**
- `data` (bytes): Raw audio data from device

**Returns:**
- `dict`: Channel ID to audio data mapping

**Example:**
```python
raw_data = device.read_audio_data()
channels = device.parse_channels(raw_data)
for channel_id, audio_data in channels.items():
    print(f"Channel {channel_id}: {len(audio_data)} bytes")
```

### IcecastStreamer

Handles streaming to Icecast servers.

```python
from dli_streamer import IcecastStreamer

streamer = IcecastStreamer(
    host="localhost",
    port=8000,
    mount="/emergency",
    password="hackme"
)
```

#### Constructor Parameters

- `host` (str): Icecast server hostname
- `port` (int): Icecast server port  
- `mount` (str): Mount point (must start with "/")
- `password` (str): Source password
- `username` (str): Source username (default: "source")
- `bitrate` (int): Audio bitrate in kbps (default: 128)
- `title` (str): Stream title
- `description` (str): Stream description
- `genre` (str): Stream genre
- `public` (bool): Public listing (default: False)

#### Methods

##### `connect()`
Connects to Icecast server.

```python
streamer.connect()
```

**Returns:**
- `bool`: True if connection successful

**Raises:**
- `ConnectionError`: If connection fails

##### `disconnect()`
Disconnects from Icecast server.

```python
streamer.disconnect()
```

##### `send_audio(audio_data)`
Sends audio data to Icecast stream.

```python
streamer.send_audio(audio_data)
```

**Parameters:**
- `audio_data` (bytes): PCM audio data

**Raises:**
- `IOError`: If send fails

##### `is_connected()`
Check connection status.

```python
connected = streamer.is_connected()
```

**Returns:**
- `bool`: True if connected

### ConfigManager

Manages application configuration.

```python
from config_manager import ConfigManager

config = ConfigManager("config.json")
```

#### Constructor Parameters

- `config_file` (str): Path to configuration file

#### Methods

##### `load_config()`
Loads configuration from file.

```python
config.load_config()
```

**Raises:**
- `FileNotFoundError`: If config file not found
- `ValueError`: If invalid JSON

##### `validate_config()`
Validates configuration structure and values.

```python
is_valid = config.validate_config()
```

**Returns:**
- `bool`: True if configuration is valid

##### `get_enabled_channels()`
Returns list of enabled channel configurations.

```python
channels = config.get_enabled_channels()
```

**Returns:**
- `list`: List of enabled channel dictionaries

##### `apply_preset(preset_name)`
Applies a channel preset.

```python
config.apply_preset("emergency_only")
```

**Parameters:**
- `preset_name` (str): Name of preset to apply

**Raises:**
- `ValueError`: If preset not found

##### `get_channel_config(channel_id)`
Gets configuration for specific channel.

```python
channel_config = config.get_channel_config(0)
```

**Parameters:**
- `channel_id` (int): Channel ID (0-23)

**Returns:**
- `dict`: Channel configuration

##### `set_channel_enabled(channel_id, enabled)`
Enable or disable a channel.

```python
config.set_channel_enabled(0, True)   # Enable channel 0
config.set_channel_enabled(1, False)  # Disable channel 1
```

**Parameters:**
- `channel_id` (int): Channel ID (0-23)
- `enabled` (bool): Enable/disable state

##### `save_config()`
Saves current configuration to file.

```python
config.save_config()
```

## Data Structures

### Device Information

```python
{
    "vendor_id": "0x0403",
    "product_id": "0x6001", 
    "manufacturer": "FTDI",
    "product": "FT245R USB FIFO",
    "serial_number": "A1014A1",
    "bus": 1,
    "address": 15
}
```

### Channel Configuration

```python
{
    "channel_id": 0,
    "name": "Emergency Services",
    "description": "Emergency and public safety communications",
    "enabled": True,
    "icecast": {
        "server": "localhost",
        "port": 8000,
        "mount": "/emergency",
        "password": "hackme",
        "bitrate": 128,
        "title": "Emergency Services Audio",
        "description": "Emergency communications",
        "genre": "Emergency",
        "public": False
    },
    "audio": {
        "gain": 1.0,
        "mute": False,
        "high_pass_filter": True,
        "noise_gate": True
    }
}
```

### Audio Data Format

Audio data is provided as PCM (Pulse Code Modulation):
- **Sample Rate**: 8000 Hz (configurable)
- **Bit Depth**: 16-bit signed integers
- **Channels**: Mono (single channel per stream)
- **Byte Order**: Little-endian

```python
# Audio data structure
audio_data = {
    0: b'\\x00\\x01\\x02\\x03...',  # Channel 0 PCM data
    1: b'\\x04\\x05\\x06\\x07...',  # Channel 1 PCM data
    # ... up to channel 23
}
```

## Error Handling

### Common Exceptions

#### `DeviceNotFoundError`
Raised when Digital Loggers device is not detected.

```python
try:
    device.connect()
except DeviceNotFoundError:
    print("Please connect Digital Loggers device")
```

#### `DeviceConnectionError`  
Raised when device connection fails.

```python
try:
    device.connect()
except DeviceConnectionError as e:
    print(f"Connection failed: {e}")
```

#### `IcecastConnectionError`
Raised when Icecast connection fails.

```python
try:
    streamer.connect()
except IcecastConnectionError as e:
    print(f"Icecast connection failed: {e}")
```

#### `ConfigurationError`
Raised for configuration validation errors.

```python
try:
    config.validate_config()
except ConfigurationError as e:
    print(f"Config error: {e}")
```

## Usage Examples

### Basic Device Setup

```python
from dli_streamer import DLIAudioDevice

# Initialize device
device = DLIAudioDevice()

# Find and connect
device_info = device.find_device()
if device_info:
    device.connect(device_info['serial_number'])
    device.start_streaming()
    
    # Read audio data
    while True:
        try:
            raw_data = device.read_audio_data(timeout=1000)
            channels = device.parse_channels(raw_data)
            
            # Process channel data
            for channel_id, audio_data in channels.items():
                print(f"Channel {channel_id}: {len(audio_data)} bytes")
                
        except KeyboardInterrupt:
            break
            
    device.stop_streaming()
    device.disconnect()
```

### Multi-Channel Streaming

```python
from dli_streamer import DLIAudioDevice, IcecastStreamer
from config_manager import ConfigManager

# Load configuration
config = ConfigManager("config.json")
config.load_config()

# Setup device
device = DLIAudioDevice()
device.connect()
device.start_streaming()

# Create streamers for enabled channels
streamers = {}
for channel_config in config.get_enabled_channels():
    channel_id = channel_config['channel_id']
    icecast_config = channel_config['icecast']
    
    streamer = IcecastStreamer(
        host=icecast_config['server'],
        port=icecast_config['port'],
        mount=icecast_config['mount'],
        password=icecast_config['password'],
        title=icecast_config['title']
    )
    
    if streamer.connect():
        streamers[channel_id] = streamer

# Stream audio
try:
    while True:
        raw_data = device.read_audio_data()
        channels = device.parse_channels(raw_data)
        
        for channel_id, audio_data in channels.items():
            if channel_id in streamers:
                streamers[channel_id].send_audio(audio_data)
                
except KeyboardInterrupt:
    pass
finally:
    # Cleanup
    for streamer in streamers.values():
        streamer.disconnect()
    device.stop_streaming()
    device.disconnect()
```

### Configuration Management

```python
from config_manager import ConfigManager

# Load configuration
config = ConfigManager("config.json")
config.load_config()

# Apply emergency preset
config.apply_preset("emergency_only")

# Get enabled channels
enabled = config.get_enabled_channels()
print(f"Enabled channels: {[ch['channel_id'] for ch in enabled]}")

# Modify individual channel
config.set_channel_enabled(5, True)  # Enable channel 5
config.set_channel_enabled(10, False)  # Disable channel 10

# Save changes
config.save_config()

# Validate configuration
if config.validate_config():
    print("Configuration is valid")
else:
    print("Configuration has errors")
```

## Constants

### Device Constants
```python
DLI_VENDOR_ID = 0x0403
DLI_PRODUCT_ID = 0x6001
DLI_SAMPLE_RATE = 8000
DLI_BITS_PER_SAMPLE = 16
DLI_CHANNELS = 24
```

### Network Constants
```python
DEFAULT_ICECAST_PORT = 8000
DEFAULT_BITRATE = 128
CONNECT_TIMEOUT = 5000  # milliseconds
READ_TIMEOUT = 1000     # milliseconds
```

For complete implementation examples, see the `examples/` directory.
