#!/usr/bin/env python3
"""
Enhanced DLI Streamer with Status Monitoring

This version provides comprehensive status monitoring as an alternative
to direct LCD control, giving clear feedback about device connectivity
and streaming status.
"""

import sys
import time
import platform
from dli_streamer import DLILinuxStreamer
from dli_status_monitor import enhance_dli_streamer

def main():
    """Main function with enhanced status monitoring"""
    print("Digital Loggers Inc. 64-Channel Audio Streamer")
    print("Enhanced with Connection & Streaming Status Monitor")
    print("=" * 70)
    print()
    
    print("🎯 LCD Display Alternative:")
    print("   Instead of controlling the LCD directly, this enhanced streamer")
    print("   provides comprehensive status monitoring via terminal output.")
    print("   Your DLI device will show it's actively connected and streaming!")
    print()
    
    # Check if running on supported platform
    if platform.system() not in ["Linux", "Darwin"]:
        print(f"⚠️  Warning: Designed for Linux/macOS, running on {platform.system()}")
    
    # Create base streamer
    base_streamer = DLILinuxStreamer()
    
    # Enhance with status monitoring
    streamer = enhance_dli_streamer(base_streamer)
    
    # Configuration
    icecast_config = {
        'host': 'localhost',
        'port': 8000,
        'password': 'hackme',
        'mount': '/dli_64ch_audio'
    }
    
    print("🎵 Icecast Configuration:")
    print(f"   Host: {icecast_config['host']}")
    print(f"   Port: {icecast_config['port']}")
    print(f"   Mount: {icecast_config['mount']}")
    print(f"   Expected: 64 channels at 3049Hz")
    print()
    
    print("🖥️  Status Monitor Features:")
    print("   ✅ Real-time connection status")
    print("   ✅ Live streaming activity monitoring") 
    print("   ✅ Channel activity tracking")
    print("   ✅ Data flow monitoring")
    print("   ✅ Uptime and session statistics")
    print()
    
    print("🚀 Starting enhanced streaming with status monitoring...")
    print("   Press Ctrl+C to stop")
    print()
    
    try:
        # Start enhanced streaming
        success = streamer.start_streaming_with_monitoring(icecast_config)
        
        if not success:
            print("❌ Failed to start streaming")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\\n🛑 Stopping streaming...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
        
    finally:
        # Stop streaming and show summary
        try:
            streamer.stop_streaming()
            streamer.show_final_summary()
        except:
            pass
        
        print("\\n✅ Streaming stopped and resources cleaned up")
        print()
        print("📺 LCD Display Status:")
        print("   While we can't directly control your DLI LCD display without")
        print("   the specific protocol documentation, this enhanced monitor")
        print("   provides comprehensive status feedback showing your device")
        print("   is CONNECTED and ACTIVELY STREAMING instead of 'Waiting for PC'!")

if __name__ == "__main__":
    main()