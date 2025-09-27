#!/usr/bin/env python3
"""
Single Channel Streaming Example

Demonstrates basic streaming of one audio channel to Icecast.
"""

import time
import logging
from dli_streamer import DLIAudioDevice, IcecastStreamer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Stream a single channel to Icecast."""
    
    # Configuration
    ICECAST_CONFIG = {
        'host': 'localhost',
        'port': 8000,
        'mount': '/emergency',
        'password': 'hackme',
        'title': 'Emergency Services',
        'description': 'Emergency communications audio',
        'genre': 'Public Safety',
        'bitrate': 128
    }
    
    # Initialize device
    logger.info("Initializing Digital Loggers device...")
    device = DLIAudioDevice()
    
    # Find and connect to device
    device_info = device.find_device()
    if not device_info:
        logger.error("Digital Loggers device not found!")
        return False
        
    logger.info(f"Found device: {device_info['manufacturer']} {device_info['product']}")
    logger.info(f"Serial: {device_info['serial_number']}")
    
    # Connect to device
    if not device.connect(device_info['serial_number']):
        logger.error("Failed to connect to device")
        return False
        
    logger.info("Connected to Digital Loggers device")
    
    # Initialize Icecast streamer
    logger.info("Connecting to Icecast server...")
    streamer = IcecastStreamer(**ICECAST_CONFIG)
    
    if not streamer.connect():
        logger.error("Failed to connect to Icecast server")
        device.disconnect()
        return False
        
    logger.info(f"Connected to Icecast: {ICECAST_CONFIG['host']}:{ICECAST_CONFIG['port']}{ICECAST_CONFIG['mount']}")
    
    # Start streaming
    try:
        device.start_streaming()
        logger.info("Audio streaming started. Press Ctrl+C to stop.")
        
        bytes_streamed = 0
        start_time = time.time()
        
        while True:
            try:
                # Read audio data from device
                raw_data = device.read_audio_data(timeout=1000)
                
                # Parse channels (we only want channel 0)
                channels = device.parse_channels(raw_data)
                
                if 0 in channels:
                    # Stream channel 0 audio
                    audio_data = channels[0]
                    streamer.send_audio(audio_data)
                    
                    bytes_streamed += len(audio_data)
                    
                    # Log progress every 10 seconds
                    elapsed = time.time() - start_time
                    if elapsed >= 10:
                        rate_kbps = (bytes_streamed * 8) / (elapsed * 1000)
                        logger.info(f"Streaming: {rate_kbps:.1f} kbps, {bytes_streamed:,} bytes total")
                        bytes_streamed = 0
                        start_time = time.time()
                        
            except TimeoutError:
                logger.warning("Audio read timeout - retrying...")
                continue
                
            except Exception as e:
                logger.error(f"Streaming error: {e}")
                break
                
    except KeyboardInterrupt:
        logger.info("Stopping streaming...")
        
    finally:
        # Cleanup
        device.stop_streaming()
        device.disconnect()
        streamer.disconnect()
        logger.info("Streaming stopped and resources cleaned up")
        
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
