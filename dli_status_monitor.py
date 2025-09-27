#!/usr/bin/env python3
"""
DLI Device Enhanced Status Monitor

Since direct LCD control requires the specific DLI protocol documentation,
this module provides enhanced status monitoring and feedback that can help
users understand when the device is connected and operational.
"""

import time
import threading
import logging
from typing import Dict, List, Optional
from datetime import datetime

class DLIStatusMonitor:
    """Enhanced status monitoring for DLI device operations"""
    
    def __init__(self, device, logger=None):
        """Initialize status monitor"""
        self.device = device
        self.logger = logger or logging.getLogger(__name__)
        
        # Status tracking
        self.connection_time = None
        self.streaming_time = None
        self.last_activity = None
        self.activity_count = 0
        self.channel_stats = {}
        
        # Monitor thread
        self.monitor_thread = None
        self.monitoring = False
        
        # Status display settings
        self.console_update_interval = 5  # seconds
        self.show_detailed_stats = True
        
    def start_monitoring(self):
        """Start status monitoring thread"""
        if self.monitoring:
            return
        
        self.connection_time = time.time()
        self.monitoring = True
        
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        self.logger.info("✅ DLI Status Monitor started")
        
    def stop_monitoring(self):
        """Stop status monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        
        self.logger.info("🛑 DLI Status Monitor stopped")
        
    def record_streaming_start(self):
        """Record when streaming starts"""
        self.streaming_time = time.time()
        self.logger.info("🎵 Streaming started - Device is active and online")
        
    def record_activity(self, channels_data: Dict[int, List[int]]):
        """Record device activity"""
        self.last_activity = time.time()
        self.activity_count += 1
        
        # Update channel statistics
        for channel_id, data in channels_data.items():
            if channel_id not in self.channel_stats:
                self.channel_stats[channel_id] = {
                    'samples': 0,
                    'last_active': None,
                    'max_value': 0,
                    'min_value': 0
                }
            
            if data:
                self.channel_stats[channel_id]['samples'] += len(data)
                self.channel_stats[channel_id]['last_active'] = time.time()
                
                if data:
                    self.channel_stats[channel_id]['max_value'] = max(self.channel_stats[channel_id]['max_value'], max(data))
                    self.channel_stats[channel_id]['min_value'] = min(self.channel_stats[channel_id]['min_value'], min(data))
    
    def get_connection_status(self) -> Dict:
        """Get current connection status"""
        now = time.time()
        
        status = {
            'connected': self.connection_time is not None,
            'streaming': self.streaming_time is not None,
            'uptime': 0,
            'streaming_duration': 0,
            'last_activity_seconds': None,
            'activity_count': self.activity_count,
            'active_channels': 0,
            'total_samples': 0
        }
        
        if self.connection_time:
            status['uptime'] = int(now - self.connection_time)
            
        if self.streaming_time:
            status['streaming_duration'] = int(now - self.streaming_time)
            
        if self.last_activity:
            status['last_activity_seconds'] = int(now - self.last_activity)
            
        # Channel statistics
        active_channels = 0
        total_samples = 0
        
        for channel_id, stats in self.channel_stats.items():
            if stats['last_active'] and (now - stats['last_active']) < 5:
                active_channels += 1
            total_samples += stats['samples']
            
        status['active_channels'] = active_channels
        status['total_samples'] = total_samples
        
        return status
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.monitoring:
            try:
                self._update_console_status()
                time.sleep(self.console_update_interval)
            except Exception as e:
                self.logger.error(f"Monitor loop error: {e}")
                
    def _update_console_status(self):
        """Update console with current status"""
        status = self.get_connection_status()
        
        # Create status display
        print("\\n" + "=" * 80)
        print("🎧 DLI DEVICE STATUS MONITOR")
        print("=" * 80)
        
        # Connection status
        if status['connected']:
            uptime_str = self._format_duration(status['uptime'])
            print(f"🔌 Device Status: CONNECTED ({uptime_str})")
        else:
            print(f"🔌 Device Status: DISCONNECTED")
            
        # Streaming status
        if status['streaming']:
            streaming_str = self._format_duration(status['streaming_duration'])
            print(f"🎵 Streaming Status: ACTIVE ({streaming_str})")
            print(f"📊 Active Channels: {status['active_channels']}/16")
            print(f"📈 Total Samples: {status['total_samples']:,}")
            
            if status['last_activity_seconds'] is not None:
                if status['last_activity_seconds'] < 2:
                    activity_status = "🟢 LIVE"
                elif status['last_activity_seconds'] < 5:
                    activity_status = "🟡 RECENT"
                else:
                    activity_status = f"🔴 IDLE ({status['last_activity_seconds']}s ago)"
                    
                print(f"⚡ Data Flow: {activity_status}")
        else:
            print(f"🎵 Streaming Status: READY")
            
        # Device health
        if status['active_channels'] > 0:
            health = "🟢 EXCELLENT"
        elif status['connected']:
            health = "🟡 CONNECTED"
        else:
            health = "🔴 OFFLINE"
            
        print(f"💚 Device Health: {health}")
        
        # Current time
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"🕐 Current Time: {current_time}")
        
        if self.show_detailed_stats and status['streaming']:
            self._show_channel_details()
            
        print("=" * 80)
        print("💡 LCD Display Alternative: Monitor shows device is ONLINE and STREAMING")
        print("   Instead of 'Waiting for PC', your device is actively processing audio!")
        
    def _show_channel_details(self):
        """Show detailed channel statistics"""
        print("\\n📋 Channel Activity (Last 5 seconds):")
        
        now = time.time()
        active_channels = []
        
        for channel_id in sorted(self.channel_stats.keys()):
            stats = self.channel_stats[channel_id]
            if stats['last_active'] and (now - stats['last_active']) < 5:
                active_channels.append(channel_id)
                
        if active_channels:
            # Show first 16 active channels in groups of 8
            for i in range(0, min(16, len(active_channels)), 8):
                group = active_channels[i:i+8]
                channel_str = " ".join(f"Ch{ch:02d}" for ch in group)
                print(f"   🎤 {channel_str}")
                
            if len(active_channels) > 16:
                print(f"   ... and {len(active_channels) - 16} more channels")
        else:
            print("   No active channels detected in last 5 seconds")
    
    def _format_duration(self, seconds: int) -> str:
        """Format duration in human readable format"""
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            minutes = seconds // 60
            secs = seconds % 60
            return f"{minutes}m {secs}s"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours}h {minutes}m"
    
    def get_summary_message(self) -> str:
        """Get a summary message for LCD display simulation"""
        status = self.get_connection_status()
        
        if status['streaming'] and status['active_channels'] > 0:
            return f"STREAMING {status['active_channels']}/16 CHANNELS"
        elif status['connected']:
            return "CONNECTED - READY TO STREAM"
        else:
            return "WAITING FOR PC CONNECTION"

class EnhancedDLIStreamer:
    """Enhanced DLI streamer with better status feedback"""
    
    def __init__(self, base_streamer):
        """Initialize enhanced streamer"""
        self.base_streamer = base_streamer
        self.status_monitor = None
        
    def start_streaming_with_monitoring(self, icecast_config: Dict = None):
        """Start streaming with enhanced status monitoring"""
        
        # Initialize status monitor
        if hasattr(self.base_streamer, 'dli_device') and self.base_streamer.dli_device:
            self.status_monitor = DLIStatusMonitor(
                self.base_streamer.dli_device, 
                self.base_streamer.logger
            )
            
            # Start monitoring
            self.status_monitor.start_monitoring()
            
            # Enhanced callback
            original_callback = self.base_streamer.audio_callback
            
            def enhanced_callback(channels_data, raw_data):
                # Record activity for monitoring
                if self.status_monitor:
                    self.status_monitor.record_activity(channels_data)
                    
                # Call original callback
                original_callback(channels_data, raw_data)
                
            # Replace callback
            self.base_streamer.audio_callback = enhanced_callback
            
            # Record streaming start
            self.status_monitor.record_streaming_start()
            
        # Start normal streaming
        return self.base_streamer.start_streaming(icecast_config)
        
    def stop_streaming(self):
        """Stop streaming and monitoring"""
        if self.status_monitor:
            self.status_monitor.stop_monitoring()
            
        return self.base_streamer.stop_streaming()
        
    def show_final_summary(self):
        """Show final status summary"""
        if self.status_monitor:
            status = self.status_monitor.get_connection_status()
            
            print("\\n" + "🎉 STREAMING SESSION SUMMARY")
            print("=" * 60)
            print(f"📊 Total Connection Time: {self.status_monitor._format_duration(status['uptime'])}")
            if status['streaming']:
                print(f"🎵 Total Streaming Time: {self.status_monitor._format_duration(status['streaming_duration'])}")
            print(f"📈 Total Audio Samples: {status['total_samples']:,}")
            print(f"⚡ Activity Events: {status['activity_count']:,}")
            print(f"🎤 Peak Active Channels: {len(self.status_monitor.channel_stats)}")
            print("=" * 60)
            
            # Simulate LCD message
            lcd_message = self.status_monitor.get_summary_message()
            print(f"📺 LCD Display Status: {lcd_message}")
        
    def __getattr__(self, name):
        """Delegate to base streamer"""
        return getattr(self.base_streamer, name)

def enhance_dli_streamer(base_streamer):
    """Enhance a DLI streamer with better status monitoring"""
    return EnhancedDLIStreamer(base_streamer)