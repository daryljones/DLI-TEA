#!/usr/bin/env python3
"""
Digital Loggers Inc. 64-Channel Audio Device Linux Driver
For streaming 64 channels of communications audio to Icecast AND recording to WAV files

This script streams to Icecast while simultaneously writing test WAV files for verification.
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
import wave
import os
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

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

# Digital Loggers Inc. device constants
DLI_VENDOR_ID = 0x0403  # FTDI vendor ID
DLI_PRODUCT_ID = 0x6010  # FT2232H - Current device (FTWIQIS4)
DLI_SERIAL = "FTWIQIS4"  # Current device serial
DLI_CHANNELS = 64       # Number of audio channels (detected from new device)
DLI_SAMPLE_RATE = 3049  # Actual sample rate per channel for new device
DLI_BITS_PER_SAMPLE = 16

class DLIAudioStreamerWithRecording:
    """Digital Loggers Inc. audio device with Icecast streaming and WAV recording."""
    
    def __init__(self, serial_number: str = None):
        self.serial_number = serial_number or DLI_SERIAL
        self.ftdi_device = None
        self.is_streaming = False
        self.channels = DLI_CHANNELS
        self.sample_rate = DLI_SAMPLE_RATE
        self.bits_per_sample = DLI_BITS_PER_SAMPLE
        
        # Recording setup
        self.wav_files = {}
        self.wav_writers = {}
        self.recording_enabled = True
        self.max_recording_duration = 30  # seconds
        self.recording_start_time = None
        
        # Set up logging
        logging.basicConfig(level=logging.INFO, 
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # Create recordings directory
        self.recordings_dir = "recordings"
        os.makedirs(self.recordings_dir, exist_ok=True)
        
    def detect_device(self) -> bool:
        """Detect if the Digital Loggers device is connected."""
        if not PYFTDI_AVAILABLE:
            self.logger.error("pyftdi not available. Install with: pip install pyftdi")
            return False
        
        try:
            # Find FTDI devices
            devices = Ftdi.list_devices()
            
            for device in devices:
                # Handle the new device structure: (UsbDeviceDescriptor, interface_count)
                if len(device) == 2:
                    device_desc, interface_count = device
                    vendor_id = device_desc.vid
                    product_id = device_desc.pid
                    serial = device_desc.sn
                else:
                    # Fallback for older structure
                    vendor_id, product_id = device[:2]
                    serial = device[2] if len(device) > 2 else None
                
                if vendor_id == DLI_VENDOR_ID and product_id == DLI_PRODUCT_ID:
                    if not self.serial_number or serial == self.serial_number:
                        self.logger.info(f"Found Digital Loggers device: FTDI Device {vendor_id:04x}:{product_id:04x}")
                        self.logger.info(f"  Serial: '{serial}'")
                        return True
            
            self.logger.error(f"Digital Loggers device not found (looking for serial: {self.serial_number})")
            return False
            
        except Exception as e:
            self.logger.error(f"Error detecting device: {e}")
            return False
    
    def connect(self) -> bool:
        """Connect to the Digital Loggers device."""
        if not self.detect_device():
            return False
        
        try:
            self.ftdi_device = Ftdi()
            
            # Try different connection URLs
            connection_urls = [
                f"ftdi://::{self.serial_number}/1",
                f"ftdi://0x{DLI_VENDOR_ID:04x}:0x{DLI_PRODUCT_ID:04x}:{self.serial_number}/1",
                f"ftdi://{DLI_VENDOR_ID:04x}:{DLI_PRODUCT_ID:04x}:{self.serial_number}/1"
            ]
            
            for url in connection_urls:
                try:
                    self.logger.info(f"Attempting to connect with serial: '{self.serial_number}'")
                    self.logger.info(f"Trying URL: {url}")
                    self.ftdi_device.open_from_url(url)
                    self.logger.info(f"Successfully connected with URL: {url}")
                    break
                except Exception as e:
                    self.logger.debug(f"Failed to connect with URL {url}: {e}")
                    continue
            else:
                # Try by vendor/product ID only
                self.logger.info(f"Trying to open by vendor/product: 0x{DLI_VENDOR_ID:04x}:0x{DLI_PRODUCT_ID:04x}")
                self.ftdi_device.open(DLI_VENDOR_ID, DLI_PRODUCT_ID)
                self.logger.info(f"Successfully connected by vendor/product ID: 0x{DLI_VENDOR_ID:04x}:0x{DLI_PRODUCT_ID:04x}")
            
            # Configure for high-speed data transfer
            self.ftdi_device.set_bitmode(0, Ftdi.BitMode.RESET)
            time.sleep(0.1)
            self.ftdi_device.set_bitmode(0, Ftdi.BitMode.SYNCFF)
            
            self.logger.info("Successfully connected to Digital Loggers device")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to device: {e}")
            return False
    
    def read_audio_data(self, chunk_size: int = 8192) -> bytes:
        """Read raw audio data from the device."""
        if not self.ftdi_device:
            return b''
        
        try:
            data = self.ftdi_device.read_data(chunk_size)
            return data
        except Exception as e:
            self.logger.error(f"Error reading audio data: {e}")
            return b''
    
    def parse_audio_channels(self, raw_data: bytes) -> Dict[int, List[int]]:
        """Parse raw data into individual channel samples."""
        if not raw_data:
            return {}
        
        channels_data = {ch: [] for ch in range(self.channels)}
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
    
    def setup_wav_recording(self):
        """Set up WAV file recording for selected channels."""
        if not self.recording_enabled:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Record first 8 channels for testing
        test_channels = [0, 1, 2, 3, 4, 5, 6, 7]
        
        for channel in test_channels:
            filename = f"{self.recordings_dir}/dli_stream_ch{channel:02d}_{timestamp}.wav"
            self.wav_files[channel] = wave.open(filename, 'wb')
            self.wav_files[channel].setnchannels(1)  # Mono
            self.wav_files[channel].setsampwidth(2)  # 16-bit
            self.wav_files[channel].setframerate(self.sample_rate)
            
            self.logger.info(f"Recording channel {channel} to: {filename}")
    
    def write_wav_samples(self, channels_data: Dict[int, List[int]]):
        """Write samples to WAV files."""
        if not self.recording_enabled or not self.wav_files:
            return
        
        # Check recording duration
        if (self.recording_start_time and 
            time.time() - self.recording_start_time > self.max_recording_duration):
            self.stop_wav_recording()
            return
        
        for channel, wav_file in self.wav_files.items():
            if channel in channels_data and channels_data[channel]:
                # Convert samples to bytes
                sample_data = struct.pack('<' + 'h' * len(channels_data[channel]), 
                                        *channels_data[channel])
                wav_file.writeframes(sample_data)
    
    def stop_wav_recording(self):
        """Stop WAV recording and close files."""
        if not self.wav_files:
            return
        
        self.logger.info("Stopping WAV recording...")
        for channel, wav_file in self.wav_files.items():
            wav_file.close()
            self.logger.info(f"Closed recording for channel {channel}")
        
        self.wav_files.clear()
        self.recording_enabled = False
    
    def connect_to_icecast(self, host: str, port: int, password: str, mount: str) -> socket.socket:
        """Connect to Icecast server."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((host, port))
            
            # Send Icecast SOURCE request
            request = f"SOURCE {mount} HTTP/1.0\\r\\n"
            request += f"Authorization: Basic {self._encode_auth('source', password)}\\r\\n"
            request += "User-Agent: DLI-Audio-Streamer/1.0\\r\\n"
            request += "Content-Type: audio/mpeg\\r\\n"
            request += "Ice-Name: DLI 64-Channel Audio\\r\\n"
            request += "Ice-Description: Digital Loggers 64-Channel Communications Audio\\r\\n"
            request += "Ice-Genre: Communications\\r\\n"
            request += "Ice-Public: 0\\r\\n"
            request += "\\r\\n"
            
            sock.send(request.encode())
            
            # Read response
            response = sock.recv(4096).decode()
            if "200 OK" in response:
                self.logger.info("Connected to Icecast server")
                return sock
            else:
                self.logger.error(f"Icecast connection failed: {response}")
                return None
                
        except Exception as e:
            self.logger.error(f"Failed to connect to Icecast: {e}")
            return None
    
    def _encode_auth(self, username: str, password: str) -> str:
        """Encode username:password for basic auth."""
        import base64
        credentials = f"{username}:{password}"
        return base64.b64encode(credentials.encode()).decode()
    
    def stream_with_recording(self, icecast_config: dict):
        """Main streaming loop with WAV recording."""
        # Connect to device
        if not self.connect():
            self.logger.error("Failed to connect to device")
            return False
        
        # Connect to Icecast
        icecast_sock = self.connect_to_icecast(
            icecast_config.get('host', 'localhost'),
            icecast_config.get('port', 8000),
            icecast_config.get('password', 'hackme'),
            icecast_config.get('mount', '/dli_64ch_audio')
        )
        
        if not icecast_sock:
            self.logger.error("Failed to connect to Icecast")
            return False
        
        # Setup WAV recording
        self.setup_wav_recording()
        self.recording_start_time = time.time()
        
        # Start streaming
        self.is_streaming = True
        self.logger.info("Streaming started! Press Ctrl+C to stop.")
        
        try:
            while self.is_streaming:
                # Read audio data
                raw_data = self.read_audio_data(8192)
                
                if raw_data:
                    # Parse into channels
                    channels_data = self.parse_audio_channels(raw_data)
                    
                    # Count active channels
                    active_channels = sum(1 for ch_data in channels_data.values() if ch_data)
                    
                    # Write to WAV files
                    self.write_wav_samples(channels_data)
                    
                    # Simple audio data for Icecast (channel 0)
                    if 0 in channels_data and channels_data[0]:
                        # Convert to bytes for streaming
                        audio_bytes = struct.pack('<' + 'h' * len(channels_data[0]), 
                                                *channels_data[0])
                        
                        try:
                            icecast_sock.send(audio_bytes)
                        except Exception as e:
                            self.logger.error(f"Error sending to Icecast: {e}")
                            break
                    
                    # Status update
                    self.logger.info(f"Streaming... Active channels: {active_channels}/{self.channels}")
                
                time.sleep(0.1)  # Small delay
                
        except KeyboardInterrupt:
            self.logger.info("Stopping streaming...")
        except Exception as e:
            self.logger.error(f"Streaming error: {e}")
        
        finally:
            self.is_streaming = False
            self.stop_wav_recording()
            
            if icecast_sock:
                icecast_sock.close()
                self.logger.info("Disconnected from Icecast server")
            
            if self.ftdi_device:
                self.ftdi_device.close()
                self.logger.info("Disconnected from Digital Loggers device")
            
            self.logger.info("Streaming stopped and resources cleaned up")
        
        return True

def main():
    """Main function."""
    print("Digital Loggers Inc. 64-Channel Audio Linux Streamer with Recording")
    print("=" * 60)
    print()
    
    # Load configuration
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("Warning: config.json not found, using defaults")
        config = {}
    
    # Icecast configuration
    icecast_config = {
        'host': 'localhost',
        'port': 8000,
        'password': 'hackme',
        'mount': '/dli_64ch_audio'
    }
    
    print("Icecast Configuration:")
    print(f"Host: {icecast_config['host']}")
    print(f"Port: {icecast_config['port']}")
    print(f"Mount: {icecast_config['mount']}")
    print(f"Expected {DLI_CHANNELS} channels at {DLI_SAMPLE_RATE}Hz")
    print("Recording first 8 channels to WAV files for 30 seconds")
    print()
    
    # Create and start streamer
    streamer = DLIAudioStreamerWithRecording()
    streamer.stream_with_recording(icecast_config)

if __name__ == "__main__":
    main()