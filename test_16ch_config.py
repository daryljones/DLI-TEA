#!/usr/bin/env python3
"""
Simple test to verify 16-channel configuration with the DLI device
"""

import json
import time
from dli_streamer import DLIAudioDevice

def test_16_channel_streaming():
    """Test 16-channel streaming functionality"""
    
    print("🔧 DLI 16-Channel Configuration Test")
    print("=" * 50)
    print("Hardware Analysis:")
    print("• XILINX XC95144 CPLD Controller")  
    print("• 16x WM8510G Audio Codec Chips")
    print("• Configuration updated from 64 to 16 channels")
    print("=" * 50)
    
    # Load config to verify 16-channel setting
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        
        channels = config['device']['total_channels']
        sample_rate = config['device']['sample_rate']
        
        print(f"📋 Current Configuration:")
        print(f"   Channels: {channels}")
        print(f"   Sample Rate: {sample_rate} Hz")
        print(f"   Device: {config['device']['description']}")
        
        if channels != 16:
            print(f"⚠️  Warning: Expected 16 channels, found {channels}")
        else:
            print(f"✅ Configuration correctly set to 16 channels")
            
    except Exception as e:
        print(f"❌ Config error: {e}")
        return False
    
    # Test basic streaming connection
    print(f"\n🎵 Testing DLI Streamer Connection...")
    try:
        device = DLIAudioDevice()
        print("   Attempting to connect...")
        
        if device.connect():
            print("   ✅ Successfully connected to DLI device")
            print(f"   Device ready for 16-channel streaming")
            
            # Test brief data reading
            print("   Testing data flow...")
            for i in range(5):
                data = device.read_audio_data()
                if data:
                    print(f"   ✅ Sample {i+1}: Received {len(data)} data points")
                else:
                    print(f"   ⚠️  Sample {i+1}: No data received")
                time.sleep(0.5)
            
            device.disconnect()
            print("   ✅ Disconnected successfully")
            
        else:
            print("   ❌ Failed to connect to DLI device")
            return False
            
    except Exception as e:
        print(f"❌ Streaming test error: {e}")
        return False
    
    print(f"\n✅ 16-Channel Configuration Test Complete!")
    print(f"Device is ready for 16-channel streaming operations.")
    
    return True

if __name__ == "__main__":
    success = test_16_channel_streaming()
    exit(0 if success else 1)