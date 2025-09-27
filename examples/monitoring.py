#!/usr/bin/env python3
"""
Monitoring and Statistics Example

Demonstrates real-time monitoring of streaming performance and statistics.
"""

import time
import threading
import logging
from collections import defaultdict, deque
from dli_streamer import DLIAudioDevice, IcecastStreamer
from config_manager import ConfigManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StreamingMonitor:
    """Monitor streaming performance and statistics."""
    
    def __init__(self):
        self.stats = defaultdict(lambda: {
            'bytes_sent': 0,
            'packets_sent': 0,
            'errors': 0,
            'last_activity': time.time(),
            'bitrate_history': deque(maxlen=60)  # Last 60 seconds
        })
        self.start_time = time.time()
        self.running = True
        
    def record_activity(self, channel_id, bytes_sent):
        """Record streaming activity for a channel."""
        stats = self.stats[channel_id]
        stats['bytes_sent'] += bytes_sent
        stats['packets_sent'] += 1
        stats['last_activity'] = time.time()
        
        # Calculate bitrate (bits per second over last second)
        current_time = time.time()
        stats['bitrate_history'].append((current_time, bytes_sent * 8))
        
    def record_error(self, channel_id):
        """Record an error for a channel."""
        self.stats[channel_id]['errors'] += 1
        
    def get_channel_bitrate(self, channel_id):
        """Get current bitrate for a channel."""
        history = self.stats[channel_id]['bitrate_history']
        if len(history) < 2:
            return 0
            
        current_time = time.time()
        # Sum bits from last second
        total_bits = sum(bits for timestamp, bits in history 
                        if current_time - timestamp <= 1.0)
        
        return total_bits  # bits per second
        
    def get_uptime(self):
        """Get total uptime in seconds."""
        return time.time() - self.start_time
        
    def print_status(self):
        """Print current status to console."""
        uptime = self.get_uptime()
        hours = int(uptime // 3600)
        minutes = int((uptime % 3600) // 60)
        seconds = int(uptime % 60)
        
        print(f"\\n{'='*60}")
        print(f"DLI-TEA Streaming Monitor - Uptime: {hours:02d}:{minutes:02d}:{seconds:02d}")
        print(f"{'='*60}")
        
        if not self.stats:
            print("No active channels")
            return
            
        print(f"{'Ch':<3} {'Name':<20} {'Bitrate':<10} {'Sent':<12} {'Pkts':<8} {'Errs':<6} {'Last':<8}")
        print(f"{'-'*3} {'-'*20} {'-'*10} {'-'*12} {'-'*8} {'-'*6} {'-'*8}")
        
        for channel_id in sorted(self.stats.keys()):
            stats = self.stats[channel_id]
            bitrate_bps = self.get_channel_bitrate(channel_id)
            bitrate_kbps = bitrate_bps / 1000
            
            sent_mb = stats['bytes_sent'] / (1024 * 1024)
            last_activity = time.time() - stats['last_activity']
            
            status = "ACTIVE" if last_activity < 5 else "IDLE"
            
            print(f"{channel_id:<3} {'Channel ' + str(channel_id):<20} "
                  f"{bitrate_kbps:>7.1f}k {sent_mb:>9.1f}MB "
                  f"{stats['packets_sent']:>7} {stats['errors']:>5} "
                  f"{status:<8}")

def monitoring_thread(monitor):
    """Background thread for printing periodic status updates."""
    while monitor.running:
        time.sleep(10)  # Update every 10 seconds
        if monitor.running:
            monitor.print_status()

def main():
    """Main monitoring demonstration."""
    
    # Load configuration
    logger.info("Loading configuration...")
    config = ConfigManager("config.json")
    
    try:
        config.load_config()
    except FileNotFoundError:
        logger.error("config.json not found! Please run from project root.")
        return False
        
    if not config.validate_config():
        logger.error("Configuration validation failed!")
        return False
        
    # Initialize monitoring
    monitor = StreamingMonitor()
    
    # Start monitoring thread
    monitor_thread = threading.Thread(target=monitoring_thread, args=(monitor,))
    monitor_thread.daemon = True
    monitor_thread.start()
    
    # Initialize device
    logger.info("Connecting to Digital Loggers device...")
    device = DLIAudioDevice()
    
    device_info = device.find_device()
    if not device_info:
        logger.error("Digital Loggers device not found!")
        return False
        
    if not device.connect(device_info['serial_number']):
        logger.error("Failed to connect to device")
        return False
        
    logger.info("Device connected successfully")
    
    # Setup streamers for enabled channels
    enabled_channels = config.get_enabled_channels()
    logger.info(f"Setting up {len(enabled_channels)} enabled channels...")
    
    streamers = {}
    
    for channel_config in enabled_channels:
        channel_id = channel_config['channel_id']
        icecast_config = channel_config['icecast']
        
        streamer = IcecastStreamer(
            host=icecast_config['server'],
            port=icecast_config['port'],
            mount=icecast_config['mount'],
            password=icecast_config['password'],
            title=icecast_config['title'],
            bitrate=icecast_config['bitrate']
        )
        
        if streamer.connect():
            streamers[channel_id] = streamer
            logger.info(f"✓ Channel {channel_id} connected to {icecast_config['mount']}")
        else:
            logger.error(f"✗ Channel {channel_id} connection failed")
            monitor.record_error(channel_id)
    
    logger.info(f"Successfully connected {len(streamers)}/{len(enabled_channels)} channels")
    
    # Start streaming with monitoring
    try:
        device.start_streaming()
        logger.info("Streaming started with monitoring. Press Ctrl+C to stop.")
        logger.info("Status updates every 10 seconds...")
        
        while True:
            try:
                # Read audio data
                raw_data = device.read_audio_data(timeout=1000)
                channels_data = device.parse_channels(raw_data)
                
                # Send to streamers and record statistics
                for channel_id, audio_data in channels_data.items():
                    if channel_id in streamers:
                        try:
                            streamers[channel_id].send_audio(audio_data)
                            monitor.record_activity(channel_id, len(audio_data))
                        except Exception as e:
                            logger.warning(f"Channel {channel_id} send error: {e}")
                            monitor.record_error(channel_id)
                            
            except TimeoutError:
                # No data available, continue
                continue
                
            except Exception as e:
                logger.error(f"Streaming error: {e}")
                break
                
    except KeyboardInterrupt:
        logger.info("Stopping streaming...")
        
    finally:
        # Stop monitoring
        monitor.running = False
        
        # Final status report
        monitor.print_status()
        
        # Cleanup
        device.stop_streaming()
        device.disconnect()
        
        for streamer in streamers.values():
            streamer.disconnect()
            
        logger.info("Monitoring completed and resources cleaned up")
        
        # Print final summary
        total_bytes = sum(stats['bytes_sent'] for stats in monitor.stats.values())
        total_packets = sum(stats['packets_sent'] for stats in monitor.stats.values())
        total_errors = sum(stats['errors'] for stats in monitor.stats.values())
        uptime = monitor.get_uptime()
        
        print(f"\\n{'='*60}")
        print("FINAL SUMMARY")
        print(f"{'='*60}")
        print(f"Total Uptime: {uptime:.1f} seconds")
        print(f"Total Data Sent: {total_bytes / (1024*1024):.1f} MB")
        print(f"Total Packets: {total_packets:,}")
        print(f"Total Errors: {total_errors}")
        print(f"Average Rate: {(total_bytes * 8) / (uptime * 1000):.1f} kbps")
        print(f"Channels Monitored: {len(monitor.stats)}")
        
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
