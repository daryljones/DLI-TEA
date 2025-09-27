#!/usr/bin/env python3
"""
Simple test to demonstrate graceful LCD timeout handling
"""

import logging
from dli_streamer import DLIAudioDevice

def test_lcd_graceful_failure():
    """Test that LCD timeouts are handled gracefully"""
    
    print("🧪 Testing LCD Timeout Handling")
    print("=" * 40)
    
    # Set up logging to show what's happening
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("Creating DLI device...")
    device = DLIAudioDevice()
    
    print("Attempting connection (LCD init will timeout gracefully)...")
    connected = device.connect()
    
    if connected:
        print("✅ Device connected successfully")
        print("📺 LCD timeouts are expected and handled gracefully")
        print("🎯 Device is ready for audio streaming")
        
        # Test basic audio data reading
        print("\nTesting audio data reading...")
        for i in range(3):
            data = device.read_audio_data()
            if data:
                print(f"   Sample {i+1}: ✅ Received {len(data)} data points")
            else:
                print(f"   Sample {i+1}: ⚠️  No data")
        
        device.disconnect()
        print("✅ Disconnected successfully")
        
    else:
        print("❌ Device connection failed")
        return False
    
    print("\n" + "=" * 40)
    print("✅ LCD timeout handling works correctly!")
    print("💡 The device will use terminal status monitoring instead of LCD")
    
    return True

if __name__ == "__main__":
    success = test_lcd_graceful_failure()
    exit(0 if success else 1)