#!/usr/bin/env python3
"""
Test LCD Display Control for DLI Device

This script tests the LCD display functionality to ensure it can update
the front panel display with connection and streaming status.
"""

import time
import logging
from dli_streamer import DLIAudioDevice
from dli_lcd_controller import enhance_dli_device

# Check if LCD is available
try:
    from dli_lcd_controller import LCDCommand
    LCD_AVAILABLE = True
except ImportError:
    LCD_AVAILABLE = False

def test_lcd_functionality():
    """Test LCD display control functionality"""
    
    # Set up logging
    logging.basicConfig(level=logging.INFO, 
                      format='%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    
    print("🖥️  DLI LCD Display Control Test")
    print("=" * 50)
    
    if not LCD_AVAILABLE:
        print("❌ LCD controller not available - check imports")
        return False
    
    print("✅ LCD controller imported successfully")
    
    # Create base device
    print("\n🔌 Connecting to DLI device...")
    base_device = DLIAudioDevice("FTWIQIS4")
    
    # Enhance with LCD control
    device = enhance_dli_device(base_device)
    logger.info("Device enhanced with LCD control")
    
    try:
        # Test connection
        if not device.connect():
            print("❌ Failed to connect to DLI device")
            return False
        
        print("✅ Connected to DLI device with LCD control")
        
        # Test LCD initialization message
        print("\n🖥️  Testing LCD display messages...")
        time.sleep(2)  # Let boot message show
        
        # Test various status messages
        test_messages = [
            ("Connection Test", lambda: device.lcd_controller.update_connection_status(True, 0, 3049)),
            ("Active Channels", lambda: device.lcd_controller.update_connection_status(True, 32, 3049)),
            ("Streaming Status", lambda: device.lcd_controller.update_streaming_status(64, 64, 30)),
            ("Long Runtime", lambda: device.lcd_controller.update_streaming_status(45, 64, 3661)),  # 1h 1m 1s
            ("Error Message", lambda: device.lcd_controller.show_error_message("USB Error")),
            ("Back to Normal", lambda: device.lcd_controller.update_connection_status(True, 64, 3049))
        ]
        
        for name, test_func in test_messages:
            print(f"   📝 {name}")
            test_func()
            time.sleep(3)  # Show each message for 3 seconds
        
        print("\n✅ LCD display test completed successfully!")
        
        # Test streaming simulation
        print("\n🎵 Simulating streaming with LCD updates...")
        start_time = time.time()
        
        for i in range(10):  # 10 seconds of simulation
            elapsed = int(time.time() - start_time)
            active_channels = min(64, (i * 8) + 16)  # Simulate ramping up channels
            
            device.lcd_controller.update_streaming_status(active_channels, 64, elapsed)
            print(f"   ⏱️  {elapsed}s - {active_channels} channels active")
            time.sleep(1)
        
        print("✅ Streaming simulation completed!")
        
        return True
        
    except Exception as e:
        logger.error(f"LCD test failed: {e}")
        return False
        
    finally:
        # Cleanup
        try:
            device.disconnect()
            print("\n🔌 Disconnected from device")
        except:
            pass

def main():
    """Main test function"""
    print("DLI LCD Display Control Test")
    print("=" * 60)
    print("This test verifies that the LCD display can be controlled")
    print("to show connection status instead of 'Waiting for PC'")
    print()
    
    success = test_lcd_functionality()
    
    if success:
        print("\n🎉 All LCD tests passed!")
        print("💡 Your DLI device LCD should now show status updates")
        print("   instead of 'Waiting for PC' when streaming")
    else:
        print("\n❌ LCD tests failed!")
        print("💡 Check device connection and LCD controller implementation")
    
    print("\n📋 Next Steps:")
    print("   1. Run the main streamer: uv run python dli_streamer.py")
    print("   2. Watch the LCD display show connection and streaming status")
    print("   3. Verify channels and uptime are displayed correctly")

if __name__ == "__main__":
    main()