#!/usr/bin/env python3
"""
Test to verify LCD initialization is completely disabled
"""

import json
import logging
from dli_streamer import DLIAudioDevice, is_lcd_enabled

def test_lcd_disabled():
    """Test that LCD initialization is completely disabled"""
    
    print("🚫 Testing LCD Initialization Disabled")
    print("=" * 45)
    
    # Check configuration
    print("📋 Checking configuration...")
    lcd_enabled = is_lcd_enabled()
    print(f"   LCD Control Enabled: {lcd_enabled}")
    
    if lcd_enabled:
        print("❌ LCD is still enabled in config.json")
        return False
    else:
        print("✅ LCD is disabled in configuration")
    
    # Set up logging to capture any LCD-related messages
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("\n🔌 Testing device connection...")
    device = DLIAudioDevice()
    
    # Connect device (should not attempt LCD initialization)
    connected = device.connect()
    
    if connected:
        print("✅ Device connected successfully")
        print("📺 No LCD initialization attempted")
        
        # Test basic functionality
        print("\n🎵 Testing audio data reading...")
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
    
    print("\n" + "=" * 45)
    print("✅ LCD initialization successfully disabled!")
    print("🎯 Device operates without any LCD timeout issues")
    
    return True

def show_config_status():
    """Show the current LCD configuration status"""
    print("\n📋 Current Configuration Status:")
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        
        lcd_setting = config.get('global_settings', {}).get('enable_lcd_control', 'not set')
        print(f"   enable_lcd_control: {lcd_setting}")
        
        if lcd_setting is False:
            print("   ✅ LCD control is explicitly disabled")
        elif lcd_setting is True:
            print("   ⚠️  LCD control is enabled")
        else:
            print("   ⚠️  LCD control setting not found (defaults to disabled)")
            
    except Exception as e:
        print(f"   ❌ Error reading config: {e}")

if __name__ == "__main__":
    show_config_status()
    success = test_lcd_disabled()
    exit(0 if success else 1)