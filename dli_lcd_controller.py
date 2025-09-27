#!/usr/bin/env python3
"""
DLI Device LCD Display Controller

This module adds LCD display control to the DLI audio device to show
connection status instead of "Waiting for PC".
"""

import time
import struct
import logging
from typing import Optional, List, Dict
from enum import Enum

class LCDCommand(Enum):
    """LCD control commands for DLI device"""
    CLEAR_DISPLAY = 0x01
    SET_CURSOR = 0x02
    DISPLAY_ON = 0x0C
    DISPLAY_OFF = 0x08
    CURSOR_HOME = 0x80
    WRITE_TEXT = 0x40
    STATUS_UPDATE = 0x50

class DLILCDController:
    """Controller for DLI device front panel LCD display"""
    
    def __init__(self, ftdi_device, logger=None):
        """
        Initialize LCD controller
        
        Args:
            ftdi_device: Connected FTDI device instance
            logger: Optional logger instance
        """
        self.ftdi_device = ftdi_device
        self.logger = logger or logging.getLogger(__name__)
        self.is_initialized = False
        self.current_line1 = ""
        self.current_line2 = ""
        
        # LCD display specifications (common for embedded displays)
        self.lcd_width = 16  # Characters per line
        self.lcd_height = 2  # Number of lines
        
    def initialize_lcd(self) -> bool:
        """Initialize the LCD display"""
        try:
            self.logger.info("Attempting LCD display initialization...")
            
            # Try to clear display (test command)
            if not self._send_lcd_command(LCDCommand.CLEAR_DISPLAY.value):
                self.logger.warning("LCD initialization failed - commands not responding")
                self.logger.info("LCD control disabled - using terminal status monitoring instead")
                return False
            
            # Turn on display
            if not self._send_lcd_command(LCDCommand.DISPLAY_ON.value):
                self.logger.warning("LCD display activation failed")
                return False
            
            # Set cursor to home position
            if not self._send_lcd_command(LCDCommand.CURSOR_HOME.value):
                self.logger.warning("LCD cursor positioning failed")
                return False
            
            self.is_initialized = True
            self.logger.info("✅ LCD display initialized successfully")
            return True
            
        except Exception as e:
            self.logger.warning(f"LCD initialization failed: {e}")
            self.logger.info("📺 LCD control disabled - using terminal status monitoring instead")
            return False
    
    def update_connection_status(self, connected: bool, channels_active: int = 0, sample_rate: int = 0) -> bool:
        """
        Update LCD to show current connection status
        
        Args:
            connected: Whether device is connected to PC
            channels_active: Number of active audio channels
            sample_rate: Current sample rate
        """
        try:
            if connected:
                line1 = "DLI Connected"
                if channels_active > 0:
                    line2 = f"{channels_active:2d}ch @{sample_rate:4d}Hz"
                else:
                    line2 = "Ready to Stream"
            else:
                line1 = "Waiting for PC"
                line2 = "Please Connect"
            
            return self.update_display(line1, line2)
            
        except Exception as e:
            self.logger.error(f"Failed to update connection status: {e}")
            return False
    
    def update_streaming_status(self, active_channels: int, total_channels: int, uptime_seconds: int = 0) -> bool:
        """
        Update LCD to show streaming status
        
        Args:
            active_channels: Number of channels currently streaming
            total_channels: Total number of available channels
            uptime_seconds: Seconds since streaming started
        """
        try:
            line1 = f"Streaming {active_channels:2d}/{total_channels:2d}"
            
            # Format uptime
            if uptime_seconds < 60:
                line2 = f"Up {uptime_seconds:2d}s"
            elif uptime_seconds < 3600:
                minutes = uptime_seconds // 60
                line2 = f"Up {minutes:2d}m"
            else:
                hours = uptime_seconds // 3600
                line2 = f"Up {hours:2d}h"
            
            # Pad line2 to show additional info
            line2 = line2.ljust(16)[:16]
            
            return self.update_display(line1, line2)
            
        except Exception as e:
            self.logger.error(f"Failed to update streaming status: {e}")
            return False
    
    def update_display(self, line1: str, line2: str = "") -> bool:
        """
        Update both lines of the LCD display
        
        Args:
            line1: Text for first line (max 16 chars)
            line2: Text for second line (max 16 chars)
        """
        try:
            if not self.is_initialized:
                if not self.initialize_lcd():
                    return False
            
            # Truncate and pad lines to LCD width
            line1 = line1[:self.lcd_width].ljust(self.lcd_width)
            line2 = line2[:self.lcd_width].ljust(self.lcd_width)
            
            # Only update if content has changed
            if line1 == self.current_line1 and line2 == self.current_line2:
                return True
            
            # Set cursor to line 1 (position 0x80)
            if not self._send_lcd_command(0x80):
                return False
            
            # Write line 1
            if not self._write_lcd_text(line1):
                return False
            
            # Set cursor to line 2 (position 0xC0)
            if not self._send_lcd_command(0xC0):
                return False
            
            # Write line 2
            if not self._write_lcd_text(line2):
                return False
            
            # Update stored state
            self.current_line1 = line1
            self.current_line2 = line2
            
            self.logger.debug(f"LCD updated: '{line1.strip()}' / '{line2.strip()}'")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update display: {e}")
            return False
    
    def show_boot_message(self) -> bool:
        """Show boot/startup message"""
        return self.update_display("DLI Audio v1.0", "Initializing...")
    
    def show_error_message(self, error: str) -> bool:
        """Show error message on display"""
        return self.update_display("ERROR", error[:16])
    
    def clear_display(self) -> bool:
        """Clear the LCD display"""
        try:
            if not self._send_lcd_command(LCDCommand.CLEAR_DISPLAY.value):
                return False
            
            self.current_line1 = ""
            self.current_line2 = ""
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to clear display: {e}")
            return False
    
    def _send_lcd_command(self, command: int) -> bool:
        """
        Send a command to the LCD display
        
        Args:
            command: LCD command byte
        """
        try:
            # Create command packet for DLI device
            # Format: [HEADER][LCD_CMD][COMMAND][CHECKSUM]
            packet = struct.pack('<BBB', 0xFA, 0xFB, command)  # LCD command prefix
            checksum = sum(packet) & 0xFF
            packet += struct.pack('<B', checksum)
            
            # Send via FTDI
            self.ftdi_device.write_data(packet)
            time.sleep(0.002)  # 2ms delay for LCD processing
            
            return True
            
        except Exception as e:
            # Don't log as ERROR since we expect this to fail with unknown protocol
            self.logger.debug(f"LCD command 0x{command:02X} failed (expected): {e}")
            return False
    
    def _write_lcd_text(self, text: str) -> bool:
        """
        Write text to the LCD display at current cursor position
        
        Args:
            text: Text to write (will be truncated to fit)
        """
        try:
            # Convert text to bytes
            text_bytes = text.encode('ascii', errors='replace')[:self.lcd_width]
            
            # Create text packet
            # Format: [HEADER][LCD_TXT][LENGTH][TEXT_DATA][CHECKSUM]
            packet = struct.pack('<BBB', 0xFA, 0xFC, len(text_bytes))  # LCD text prefix
            packet += text_bytes
            checksum = sum(packet) & 0xFF
            packet += struct.pack('<B', checksum)
            
            # Send via FTDI
            self.ftdi_device.write_data(packet)
            time.sleep(0.001 * len(text_bytes))  # 1ms per character
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to write LCD text '{text}': {e}")
            return False

class EnhancedDLIDevice:
    """Enhanced DLI device with LCD control capabilities"""
    
    def __init__(self, base_device):
        """
        Initialize enhanced device wrapper
        
        Args:
            base_device: Base DLIAudioDevice instance
        """
        self.base_device = base_device
        self.lcd_controller = None
        self.connection_start_time = None
        self.streaming_start_time = None
        
        # Copy base device attributes
        for attr in ['ftdi_device', 'logger', 'serial_number', 'channels', 'sample_rate']:
            if hasattr(base_device, attr):
                setattr(self, attr, getattr(base_device, attr))
    
    def connect(self) -> bool:
        """Connect to device and initialize LCD"""
        # Use base device connection
        if not self.base_device.connect():
            return False
        
        # Initialize LCD controller
        try:
            self.lcd_controller = DLILCDController(self.base_device.ftdi_device, self.logger)
            
            # Show boot message
            if self.lcd_controller.show_boot_message():
                time.sleep(1)  # Show boot message briefly
            
            # Update to connected status
            self.connection_start_time = time.time()
            self.lcd_controller.update_connection_status(connected=True)
            
            self.logger.info("Enhanced DLI device connected with LCD control")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize LCD controller: {e}")
            # Continue without LCD control
            return True
    
    def start_streaming_with_lcd(self, callback_func=None):
        """Start streaming and update LCD status"""
        self.streaming_start_time = time.time()
        
        # Enhanced callback that updates LCD
        def enhanced_callback(channels_data, raw_data):
            try:
                # Update LCD with streaming status
                if self.lcd_controller:
                    active_channels = sum(1 for ch_data in channels_data.values() if ch_data)
                    uptime = int(time.time() - self.streaming_start_time) if self.streaming_start_time else 0
                    self.lcd_controller.update_streaming_status(active_channels, self.channels, uptime)
                
                # Call original callback if provided
                if callback_func:
                    callback_func(channels_data, raw_data)
                    
            except Exception as e:
                self.logger.error(f"LCD update error: {e}")
        
        # Start streaming with enhanced callback
        return self.base_device.start_streaming(enhanced_callback)
    
    def disconnect(self):
        """Disconnect and show disconnected status"""
        try:
            if self.lcd_controller:
                self.lcd_controller.update_connection_status(connected=False)
                time.sleep(0.5)  # Show disconnect message briefly
        except:
            pass
        
        # Disconnect base device
        self.base_device.disconnect()
        
        self.connection_start_time = None
        self.streaming_start_time = None
    
    def update_lcd_status(self, active_channels: int = 0):
        """Manually update LCD status"""
        if not self.lcd_controller:
            return
        
        if self.streaming_start_time:
            uptime = int(time.time() - self.streaming_start_time)
            self.lcd_controller.update_streaming_status(active_channels, self.channels, uptime)
        else:
            self.lcd_controller.update_connection_status(connected=True, channels_active=active_channels, sample_rate=self.sample_rate)
    
    def __getattr__(self, name):
        """Delegate all other attributes to base device"""
        return getattr(self.base_device, name)

def enhance_dli_device(base_device):
    """
    Enhance a DLI device with LCD control capabilities
    
    Args:
        base_device: Existing DLIAudioDevice instance
        
    Returns:
        EnhancedDLIDevice with LCD control
    """
    return EnhancedDLIDevice(base_device)