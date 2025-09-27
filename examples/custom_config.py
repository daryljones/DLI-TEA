#!/usr/bin/env python3
"""
Custom Configuration Example

Demonstrates programmatic configuration without using config.json.
"""

import logging
from config_manager import ConfigManager
from dli_streamer import DLIAudioDevice, IcecastStreamer

# Configure logging  
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_custom_config():
    """Create a custom configuration programmatically."""
    
    config = {
        "device": {
            "name": "Digital Loggers Inc. 24-Channel Audio Recorder",
            "sample_rate": 8000,
            "bits_per_sample": 16,
            "total_channels": 24
        },
        "global_settings": {
            "logging_level": "INFO",
            "chunk_size": 1024,
            "buffer_size": 100,
            "stream_timeout": 1000,
            "reconnect_attempts": 3,
            "reconnect_delay": 5
        },
        "default_icecast": {
            "server": "192.168.1.100",  # Custom server
            "port": 8000,
            "password": "my_password",
            "username": "source",
            "bitrate": 192,  # Higher quality
            "format": "mp3",
            "public": False
        },
        "channels": []
    }
    
    # Define custom channels
    channel_configs = [
        {
            "id": 0,
            "name": "Main Emergency",
            "mount": "/main_emergency",
            "enabled": True,
            "gain": 1.2,
            "filters": ["high_pass", "noise_gate"]
        },
        {
            "id": 1, 
            "name": "Police Primary",
            "mount": "/police_primary",
            "enabled": True,
            "gain": 1.0,
            "filters": ["high_pass"]
        },
        {
            "id": 2,
            "name": "Fire Department",
            "mount": "/fire_dept",
            "enabled": True,
            "gain": 1.1,
            "filters": ["noise_gate"]
        },
        {
            "id": 5,
            "name": "Highway Patrol",
            "mount": "/highway_patrol",
            "enabled": False,  # Disabled by default
            "gain": 1.0,
            "filters": []
        }
    ]
    
    # Build channel configurations
    for i in range(24):
        # Default disabled channel
        channel = {
            "channel_id": i,
            "name": f"Channel {i}",
            "description": f"Audio channel {i}",
            "enabled": False,
            "icecast": {
                "mount": f"/channel_{i:02d}",
                "title": f"Channel {i} Audio",
                "description": f"Audio from channel {i}",
                "genre": "Communications"
            },
            "audio": {
                "gain": 1.0,
                "mute": False,
                "high_pass_filter": False,
                "noise_gate": False
            }
        }
        
        # Override with custom config if available
        for custom in channel_configs:
            if custom["id"] == i:
                channel["name"] = custom["name"]
                channel["enabled"] = custom["enabled"]
                channel["icecast"]["mount"] = custom["mount"]
                channel["icecast"]["title"] = custom["name"]
                channel["audio"]["gain"] = custom["gain"]
                
                # Apply filters
                if "high_pass" in custom["filters"]:
                    channel["audio"]["high_pass_filter"] = True
                if "noise_gate" in custom["filters"]:
                    channel["audio"]["noise_gate"] = True
                break
        
        config["channels"].append(channel)
    
    return config

def main():
    """Demonstrate custom configuration usage."""
    
    logger.info("Creating custom configuration...")
    
    # Create custom config
    custom_config = create_custom_config()
    
    # Create temporary config manager
    config_manager = ConfigManager()
    config_manager.config = custom_config
    
    # Validate configuration
    if not config_manager.validate_config():
        logger.error("Custom configuration is invalid!")
        return False
        
    logger.info("Custom configuration validated successfully")
    
    # Show enabled channels
    enabled_channels = config_manager.get_enabled_channels()
    logger.info(f"Enabled channels: {len(enabled_channels)}")
    
    for channel in enabled_channels:
        logger.info(f"  Channel {channel['channel_id']}: {channel['name']} -> {channel['icecast']['mount']}")
    
    # Initialize device
    logger.info("Initializing device...")
    device = DLIAudioDevice()
    
    device_info = device.find_device()
    if not device_info:
        logger.error("Device not found!")
        return False
        
    if not device.connect(device_info['serial_number']):
        logger.error("Failed to connect to device")
        return False
        
    logger.info("Device connected successfully")
    
    # Create streamers for enabled channels
    streamers = {}
    
    for channel in enabled_channels:
        channel_id = channel['channel_id']
        icecast_config = channel['icecast']
        
        # Merge with default settings
        streamer_config = {
            **custom_config['default_icecast'],
            **icecast_config
        }
        
        logger.info(f"Setting up streamer for channel {channel_id} ({channel['name']})...")
        
        streamer = IcecastStreamer(
            host=streamer_config['server'],
            port=streamer_config['port'],
            mount=streamer_config['mount'],
            password=streamer_config['password'],
            title=streamer_config['title'],
            bitrate=streamer_config['bitrate']
        )
        
        if streamer.connect():
            streamers[channel_id] = streamer
            logger.info(f"  ✓ Connected to {streamer_config['server']}:{streamer_config['port']}{streamer_config['mount']}")
        else:
            logger.error(f"  ✗ Failed to connect channel {channel_id}")
    
    logger.info(f"Successfully connected {len(streamers)} streamers")
    
    # Demonstrate streaming (just a few seconds)
    if streamers:
        try:
            device.start_streaming()
            logger.info("Starting streaming demo (10 seconds)...")
            
            import time
            end_time = time.time() + 10
            
            while time.time() < end_time:
                try:
                    raw_data = device.read_audio_data(timeout=1000)
                    channels = device.parse_channels(raw_data)
                    
                    # Send to appropriate streamers
                    for channel_id, audio_data in channels.items():
                        if channel_id in streamers:
                            streamers[channel_id].send_audio(audio_data)
                            
                except TimeoutError:
                    continue
                    
        except KeyboardInterrupt:
            pass
            
        finally:
            device.stop_streaming()
            logger.info("Streaming demo completed")
    
    # Cleanup
    for streamer in streamers.values():
        streamer.disconnect()
    device.disconnect()
    
    logger.info("Custom configuration demo completed successfully")
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
