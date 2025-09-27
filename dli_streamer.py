#!/usr/bin/env python3
"""
Digital Loggers Inc. 16-Channel Audio Device Linux Driver
For streaming 16 channels of communications audio to an Icecast server

This script interfaces with Digital Loggers Inc. audio recording device
via FTDI FT2232H USB FIFO to capture 16-channel audio and stream to Icecast.
Hardware: XILINX XC95144 CPLD + 16x WM8510G Audio Codecs
Includes LCD front panel display control.
"""

import subprocess
import re
import sys
import platform
import json
import time
import threading
import struct
import socket
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

# Import LCD controller
try:
    from dli_lcd_controller import enhance_dli_device
    LCD_AVAILABLE = True
except ImportError:
    LCD_AVAILABLE = False

def is_lcd_enabled() -> bool:
    """Check if LCD control is enabled in configuration"""
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        return config.get('global_settings', {}).get('enable_lcd_control', False)
    except:
        return False

try:
    import usb.core
    import usb.util
    PYUSB_AVAILABLE = True
except ImportError:
    PYUSB_AVAILABLE = False

try:
    from pyftdi.ftdi import Ftdi
    from pyftdi.usbtools import UsbTools
    PYFTDI_AVAILABLE = True
except ImportError:
    PYFTDI_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from audio_converter import AudioFormatConverter, create_converter
    AUDIO_CONVERTER_AVAILABLE = True
except ImportError:
    AUDIO_CONVERTER_AVAILABLE = False

try:
    from smooth_audio import SmoothAudioBuffer
    from mp3_frame_streamer import MP3FrameStreamer
    STREAMING_MODULES_AVAILABLE = True
except ImportError:
    STREAMING_MODULES_AVAILABLE = False

# Digital Loggers Inc. device constants
DLI_VENDOR_ID = 0x0403  # FTDI vendor ID
DLI_PRODUCT_ID = 0x6010  # FT2232H - Current device (FTWIQIS4)
DLI_SERIAL = "FTWIQIS4"  # Current device serial
DLI_CHANNELS = 16       # Number of audio channels (16x WM8510G codecs)
DLI_SAMPLE_RATE = 3049  # Actual sample rate per channel for new device
DLI_BITS_PER_SAMPLE = 16

# Icecast streaming constants
ICECAST_DEFAULT_HOST = "localhost"
ICECAST_DEFAULT_PORT = 8000
ICECAST_DEFAULT_PASSWORD = "hackme"
ICECAST_DEFAULT_MOUNT = "/dli_audio"

class DLIAudioDevice:
    """Interface for Digital Loggers Inc. 24-channel audio device."""
    
    def __init__(self, serial_number: str = None):
        self.serial_number = serial_number
        self.ftdi_device = None
        self.is_streaming = False
        self.audio_buffer = []
        self.channels = DLI_CHANNELS
        self.sample_rate = DLI_SAMPLE_RATE
        self.bits_per_sample = DLI_BITS_PER_SAMPLE
        
        # Set up logging
        logging.basicConfig(level=logging.INFO, 
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
    def detect_device(self) -> bool:
        """Detect if the Digital Loggers device is connected."""
        if not PYFTDI_AVAILABLE:
            self.logger.error("pyftdi not available. Install with: pip install pyftdi")
            return False
        
        try:
            # Find FTDI devices
            devices = Ftdi.list_devices()
            
            # List of possible serial number variations
            if self.serial_number:
                possible_serials = [self.serial_number]  # User specified
            else:
                # Auto-detect current DLI device
                possible_serials = [DLI_SERIAL]
            
            for device in devices:
                # Handle different return formats from list_devices()
                if len(device) == 2:
                    # Newer format: (UsbDeviceDescriptor, index)
                    desc, idx = device
                    vendor = desc.vid
                    product = desc.pid
                    serial = desc.sn
                    description = f"FTDI Device {vendor:04x}:{product:04x}"
                elif len(device) == 5:
                    vendor, product, serial, idx, description = device
                elif len(device) == 4:
                    vendor, product, serial, idx = device
                    description = f"FTDI Device {vendor:04x}:{product:04x}"
                elif len(device) == 3:
                    vendor, product, serial = device
                    description = f"FTDI Device {vendor:04x}:{product:04x}"
                else:
                    self.logger.debug(f"Unexpected device format: {device}")
                    continue
                    
                if (vendor == DLI_VENDOR_ID and 
                    product == DLI_PRODUCT_ID and 
                    serial in possible_serials):
                    self.logger.info(f"Found Digital Loggers device: {description}")
                    self.logger.info(f"  Serial: {repr(serial)}")
                    # Update our serial number to match what was found
                    self.serial_number = serial
                    return True
            
            self.logger.warning(f"Digital Loggers device not found. Looking for serials: {possible_serials}")
            
            # Debug: show what devices were found
            if devices:
                self.logger.debug("Available FTDI devices:")
                for device in devices:
                    self.logger.debug(f"  {device}")
            else:
                self.logger.debug("No FTDI devices found")
                
            return False
            
        except Exception as e:
            self.logger.error(f"Error detecting device: {e}")
            return False
    
    def connect(self) -> bool:
        """Connect to the Digital Loggers device."""
        try:
            if not PYFTDI_AVAILABLE:
                self.logger.error("pyftdi library required")
                return False
            
            self.ftdi_device = Ftdi()
            
            # Try to open device by serial number - use the actual detected serial
            self.logger.info(f"Attempting to connect with serial: {repr(self.serial_number)}")
            
            # Try different URL formats (optimized for new device)
            urls_to_try = [
                f"ftdi://::{self.serial_number}/1",  # Generic (works best)
                f"ftdi://0x{DLI_VENDOR_ID:04x}:0x{DLI_PRODUCT_ID:04x}:{self.serial_number}/1",
                f"ftdi://{DLI_VENDOR_ID:04x}:{DLI_PRODUCT_ID:04x}:{self.serial_number}/1"
            ]
            
            connected = False
            for url in urls_to_try:
                try:
                    self.logger.info(f"Trying URL: {url}")
                    self.ftdi_device.open_from_url(url)
                    connected = True
                    self.logger.info(f"Successfully connected with URL: {url}")
                    break
                except Exception as e:
                    self.logger.debug(f"URL {url} failed: {e}")
                    continue
            
            if not connected:
                # Try opening by device index if serial doesn't work
                # Try opening by device index
                try:
                    self.logger.info(f"Trying to open by vendor/product: 0x{DLI_VENDOR_ID:04x}:0x{DLI_PRODUCT_ID:04x}")
                    self.ftdi_device.open(vendor=DLI_VENDOR_ID, product=DLI_PRODUCT_ID)
                    connected = True
                    self.logger.info(f"Successfully connected by vendor/product ID: 0x{DLI_VENDOR_ID:04x}:0x{DLI_PRODUCT_ID:04x}")
                except Exception as e:
                    self.logger.error(f"Failed to connect with product ID 0x{DLI_PRODUCT_ID:04x}: {e}")
                    return False
            
            if not connected:
                self.logger.error("All connection attempts failed")
                return False
            
            # Configure for bulk data transfer
            self.ftdi_device.set_bitmode(0x00, Ftdi.BitMode.RESET)  # Reset
            self.ftdi_device.set_bitmode(0xFF, Ftdi.BitMode.SYNCFF)  # Sync FIFO mode
            
            # Set timeouts (use the correct method name)
            try:
                self.ftdi_device.set_usb_timeout(1000)  # 1 second timeout
            except AttributeError:
                # Newer pyftdi versions might use different method
                self.ftdi_device.usb_dev.timeout = 1000
            
            self.logger.info("Successfully connected to Digital Loggers device")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to device: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from the device."""
        if self.ftdi_device:
            try:
                self.ftdi_device.close()
                self.logger.info("Disconnected from Digital Loggers device")
            except Exception as e:
                self.logger.error(f"Error disconnecting: {e}")
    
    def read_audio_data(self, chunk_size: int = 4096) -> Optional[bytes]:
        """Read raw audio data from the device."""
        if not self.ftdi_device:
            return None
        
        try:
            # Read data from FTDI FIFO
            data = self.ftdi_device.read_data(chunk_size)
            return data
        except Exception as e:
            self.logger.error(f"Error reading audio data: {e}")
            return None
    
    def parse_audio_channels(self, raw_data: bytes) -> Dict[int, List[int]]:
        """Parse raw data into individual audio channels."""
        if not raw_data:
            return {}
        
        channels_data = {i: [] for i in range(self.channels)}
        
        # Assuming interleaved 16-bit samples for 24 channels
        # Format: Ch0_L, Ch0_R, Ch1_L, Ch1_R, ..., Ch11_L, Ch11_R (if stereo pairs)
        # Or: Ch0, Ch1, Ch2, ..., Ch23 (if mono channels)
        
        bytes_per_sample = self.bits_per_sample // 8
        samples_per_frame = self.channels
        frame_size = samples_per_frame * bytes_per_sample
        
        num_frames = len(raw_data) // frame_size
        
        for frame in range(num_frames):
            frame_start = frame * frame_size
            frame_data = raw_data[frame_start:frame_start + frame_size]
            
            for ch in range(self.channels):
                sample_start = ch * bytes_per_sample
                sample_end = sample_start + bytes_per_sample
                
                if sample_end <= len(frame_data):
                    if bytes_per_sample == 2:
                        # 16-bit sample
                        sample = struct.unpack('<h', frame_data[sample_start:sample_end])[0]
                    else:
                        # 8-bit sample
                        sample = struct.unpack('B', frame_data[sample_start:sample_end])[0]
                    
                    channels_data[ch].append(sample)
        
        return channels_data
    
    def start_streaming(self, callback_func=None):
        """Start streaming audio data."""
        self.is_streaming = True
        
        def stream_thread():
            self.logger.info("Starting audio streaming...")
            
            while self.is_streaming:
                try:
                    # Read audio data
                    raw_data = self.read_audio_data()
                    
                    if raw_data:
                        # Parse into channels
                        channels_data = self.parse_audio_channels(raw_data)
                        
                        # Call callback function if provided
                        if callback_func:
                            callback_func(channels_data, raw_data)
                        
                        # Store in buffer
                        self.audio_buffer.append(channels_data)
                        
                        # Keep buffer size manageable
                        if len(self.audio_buffer) > 100:
                            self.audio_buffer.pop(0)
                    
                    time.sleep(0.001)  # Small delay to prevent overwhelming
                    
                except Exception as e:
                    self.logger.error(f"Streaming error: {e}")
                    break
            
            self.logger.info("Audio streaming stopped")
        
        # Start streaming in background thread
        stream_thread_obj = threading.Thread(target=stream_thread)
        stream_thread_obj.daemon = True
        stream_thread_obj.start()
        
        return stream_thread_obj
    
    def stop_streaming(self):
        """Stop streaming audio data."""
        self.is_streaming = False
        self.logger.info("Stopping audio streaming...")


class IcecastStreamer:
    """Stream audio data to Icecast server with configurable audio formats."""
    
    def __init__(self, host: str = ICECAST_DEFAULT_HOST,
                 port: int = ICECAST_DEFAULT_PORT,
                 password: str = ICECAST_DEFAULT_PASSWORD,
                 mount: str = ICECAST_DEFAULT_MOUNT,
                 audio_format_config: Optional[Dict] = None,
                 title: str = "Digital Loggers Audio",
                 description: str = "Communications Audio Stream",
                 genre: str = "Communications",
                 bitrate: int = 128,
                 audio_converter = None):
        self.host = host
        self.port = port
        self.password = password
        self.mount = mount
        self.title = title
        self.description = description
        self.genre = genre
        self.bitrate = bitrate
        self.connected = False
        self.socket = None
        
        # Setup audio format converter - use provided converter or create one
        self.audio_converter = audio_converter
        if self.audio_converter is None and audio_format_config and AUDIO_CONVERTER_AVAILABLE:
            try:
                self.audio_converter = create_converter(audio_format_config)
            except Exception as e:
                logging.warning(f"Failed to initialize audio converter: {e}")
        
        # Set content type based on audio format
        if self.audio_converter and hasattr(self.audio_converter, 'get_content_type'):
            if audio_format_config:
                output_format = audio_format_config.get('output_format', 'mp3')
                self.content_type = self.audio_converter.get_content_type(output_format)
            else:
                self.content_type = "audio/mpeg"
        else:
            self.content_type = "audio/mpeg"
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def connect(self) -> bool:
        """Connect to Icecast server."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            
            # Send Icecast SOURCE request
            source_request = (
                f"SOURCE {self.mount} HTTP/1.0\r\n"
                f"Authorization: Basic {self._encode_auth()}\r\n"
                f"User-Agent: DLI-Audio-Streamer/1.0\r\n"
                f"Content-Type: {self.content_type}\r\n"
                f"Ice-Name: {self.title}\r\n"
                f"Ice-Description: {self.description}\r\n"
                f"Ice-Genre: {self.genre}\r\n"
                f"Ice-Public: 0\r\n"
                f"Ice-Audio-Info: ice-samplerate={DLI_SAMPLE_RATE};ice-bitrate={self.bitrate};ice-channels=1\r\n"
                f"\r\n"
            )
            
            self.socket.send(source_request.encode())
            
            # Read response
            response = self.socket.recv(1024).decode()
            if "200 OK" in response:
                self.connected = True
                self.logger.info("Connected to Icecast server")
                return True
            else:
                self.logger.error(f"Icecast connection failed: {response}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to connect to Icecast: {e}")
            return False
    
    def _encode_auth(self) -> str:
        """Encode authentication for Icecast."""
        import base64
        auth_string = f"source:{self.password}"
        return base64.b64encode(auth_string.encode()).decode()
    
    def stream_audio(self, channels_data: Dict[int, List[int]]):
        """Stream audio data to Icecast."""
        if not self.connected or not self.socket:
            return False
        
        try:
            # Convert audio data to streaming format
            # For simplicity, we'll mix all channels or stream specific channels
            audio_data = self._prepare_audio_for_streaming(channels_data)
            
            if audio_data:
                self.socket.send(audio_data)
                return True
                
        except Exception as e:
            self.logger.error(f"Streaming error: {e}")
            self.connected = False
            
        return False
    
    def _prepare_audio_for_streaming(self, channels_data: Dict[int, List[int]]) -> bytes:
        """Prepare audio data for streaming using the configured format."""
        if not channels_data:
            return b''
        
        # Get the first available channel data
        channel_samples = None
        for channel_id in sorted(channels_data.keys()):
            if channels_data[channel_id]:
                channel_samples = channels_data[channel_id]
                break
        
        if not channel_samples:
            return b''
        
        # Convert samples to PCM bytes
        pcm_data = b''
        for sample in channel_samples[:1024]:  # Limit chunk size
            pcm_data += struct.pack('<h', sample)
        
        # Convert using the audio converter if available
        if self.audio_converter:
            try:
                # Extract format from constructor parameters if available
                output_format = 'mp3'  # default
                return self.audio_converter.convert_audio(pcm_data, output_format)
            except Exception as e:
                self.logger.warning(f"Audio conversion failed, using raw PCM: {e}")
                return pcm_data
        else:
            # Return raw PCM if no converter available
            return pcm_data

    def send_audio(self, audio_data: bytes) -> bool:
        """Send raw audio data to Icecast."""
        if not self.connected or not self.socket:
            return False
        
        try:
            self.socket.send(audio_data)
            return True
        except Exception as e:
            self.logger.error(f"Error sending audio data: {e}")
            self.connected = False
            return False

    def disconnect(self):
        """Disconnect from Icecast server."""
        if self.socket:
            try:
                self.socket.close()
                self.connected = False
                self.logger.info("Disconnected from Icecast server")
            except Exception as e:
                self.logger.error(f"Error disconnecting from Icecast: {e}")


class DLILinuxStreamer:
    """Main application for streaming DLI audio to Icecast on Linux."""
    
    def __init__(self):
        self.base_device = DLIAudioDevice()
        self.dli_device = None  # Will be set to enhanced device
        self.icecast_streamer = None
        self.is_running = False
        self.streaming_start_time = None
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def setup_icecast(self, host: str = ICECAST_DEFAULT_HOST,
                      port: int = ICECAST_DEFAULT_PORT,
                      password: str = ICECAST_DEFAULT_PASSWORD,
                      mount: str = ICECAST_DEFAULT_MOUNT):
        """Setup Icecast connection."""
        self.icecast_streamer = IcecastStreamer(host, port, password, mount)
        return self.icecast_streamer.connect()
    
    def audio_callback(self, channels_data: Dict[int, List[int]], raw_data: bytes):
        """Callback function for handling audio data."""
        if self.icecast_streamer and self.icecast_streamer.connected:
            self.icecast_streamer.stream_audio(channels_data)
        
        # Log channel activity
        active_channels = [ch for ch, data in channels_data.items() if data]
        if active_channels:
            self.logger.debug(f"Active channels: {len(active_channels)}")
    
    def start_streaming(self, icecast_config: Dict = None):
        """Start the complete streaming pipeline."""
        self.logger.info("=== Digital Loggers Inc. Linux Audio Streamer ===")
        
        # Check dependencies
        if not PYFTDI_AVAILABLE:
            self.logger.error("pyftdi not available. Install with: pip install pyftdi")
            return False
        
        # Detect device
        if not self.base_device.detect_device():
            self.logger.error("Digital Loggers device not detected")
            return False
        
        # Enhance device with LCD control if available and enabled
        if LCD_AVAILABLE and is_lcd_enabled():
            self.dli_device = enhance_dli_device(self.base_device)
            self.logger.info("LCD display control enabled")
        else:
            self.dli_device = self.base_device
            if not is_lcd_enabled():
                self.logger.info("LCD display control disabled by configuration")
            else:
                self.logger.info("LCD display control not available")
        
        # Connect to device (this will initialize LCD)
        if not self.dli_device.connect():
            self.logger.error("Failed to connect to Digital Loggers device")
            return False
        
        # Setup Icecast if config provided
        if icecast_config:
            if not self.setup_icecast(**icecast_config):
                self.logger.error("Failed to connect to Icecast server")
                return False
        
        # Start streaming with LCD updates
        self.is_running = True
        self.streaming_start_time = time.time()
        
        # Use enhanced streaming if LCD is available
        if hasattr(self.dli_device, 'start_streaming_with_lcd'):
            stream_thread = self.dli_device.start_streaming_with_lcd(self.audio_callback)
        else:
            stream_thread = self.dli_device.start_streaming(self.audio_callback)
        
        self.logger.info("Streaming started! Press Ctrl+C to stop.")
        
        try:
            while self.is_running:
                time.sleep(1)
                
                # Print status and update LCD
                if hasattr(self.dli_device, 'audio_buffer') and self.dli_device.audio_buffer:
                    last_data = self.dli_device.audio_buffer[-1]
                    active_channels = len([ch for ch, data in last_data.items() if data])
                    self.logger.info(f"Streaming... Active channels: {active_channels}/{DLI_CHANNELS}")
                    
                    # Update LCD if available
                    if hasattr(self.dli_device, 'update_lcd_status'):
                        self.dli_device.update_lcd_status(active_channels)
                
        except KeyboardInterrupt:
            self.logger.info("Stopping streaming...")
            self.stop_streaming()
        
        return True
    
    def stop_streaming(self):
        """Stop streaming and cleanup."""
        self.is_running = False
        
        if self.dli_device:
            self.dli_device.stop_streaming()
            self.dli_device.disconnect()
        
        if self.icecast_streamer:
            self.icecast_streamer.disconnect()
        
        self.logger.info("Streaming stopped and resources cleaned up")


def main():
    """Main function to run the DLI Linux audio streamer."""
    print("Digital Loggers Inc. 16-Channel Audio Linux Streamer")
    print("=" * 60)
    
    # Check if running on Linux
    if platform.system() != "Linux" and platform.system() != "Darwin":
        print("Warning: This is designed for Linux, but will attempt to run on", platform.system())
    
    # Create streamer
    streamer = DLILinuxStreamer()
    
    # Example Icecast configuration
    icecast_config = {
        'host': 'localhost',
        'port': 8000,
        'password': 'hackme',
        'mount': '/dli_24ch_audio'
    }
    
    print(f"\nIcecast Configuration:")
    print(f"Host: {icecast_config['host']}")
    print(f"Port: {icecast_config['port']}")
    print(f"Mount: {icecast_config['mount']}")
    print(f"Expected {DLI_CHANNELS} channels at {DLI_SAMPLE_RATE}Hz")
    
    if LCD_AVAILABLE:
        print("🖥️  LCD display control: ENABLED")
    else:
        print("🖥️  LCD display control: Not available")
    
    # Start streaming
    try:
        streamer.start_streaming(icecast_config)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
