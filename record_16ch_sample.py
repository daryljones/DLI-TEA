#!/usr/bin/env python3
"""
Create a 16-channel sample recording from the DLI device
Based on hardware analysis: 16x WM8510G audio codec chips
"""

import json
import time
import wave
import numpy as np
from dli_streamer import DLIAudioDevice

def record_16_channel_sample():
    """Record a sample with the correct 16-channel configuration"""
    
    print("🎵 DLI 16-Channel Sample Recording")
    print("=" * 50)
    print("Recording 10-second sample from 16 WM8510G codecs...")
    
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    channels = config['device']['total_channels']
    sample_rate = config['device']['sample_rate']
    
    print(f"Configuration: {channels} channels at {sample_rate} Hz")
    
    # Connect to device
    device = DLIAudioDevice()
    if not device.connect():
        print("❌ Failed to connect to device")
        return False
    
    print("✅ Connected to DLI device")
    
    # Record audio data
    record_duration = 10  # seconds
    total_samples = sample_rate * record_duration
    collected_samples = []
    
    print(f"Recording {record_duration} seconds...")
    
    start_time = time.time()
    sample_count = 0
    
    try:
        while sample_count < total_samples:
            data = device.read_audio_data()
            if data:
                collected_samples.extend(data)
                sample_count += len(data) // channels  # Account for interleaved channels
                
                # Progress update
                elapsed = time.time() - start_time
                if sample_count % 5000 == 0:
                    print(f"Progress: {elapsed:.1f}s - {sample_count}/{total_samples} samples")
            
            time.sleep(0.001)  # Small delay to prevent overwhelming the device
    
    except KeyboardInterrupt:
        print("\nRecording interrupted by user")
    
    device.disconnect()
    
    # Save as WAV file
    if collected_samples:
        filename = "dli_16ch_hardware_verified.wav"
        
        # Convert to numpy array and reshape for channels
        audio_data = np.array(collected_samples, dtype=np.int16)
        
        print(f"\n📊 Recording Statistics:")
        print(f"   Total samples collected: {len(collected_samples)}")
        print(f"   Audio frames: {len(collected_samples) // channels}")
        print(f"   Duration: {(len(collected_samples) // channels) / sample_rate:.2f} seconds")
        print(f"   Data range: {audio_data.min()} to {audio_data.max()}")
        print(f"   Non-zero samples: {np.count_nonzero(audio_data)}")
        
        # Save WAV file
        with wave.open(filename, 'wb') as wav_file:
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_data.tobytes())
        
        import os
        file_size = os.path.getsize(filename)
        print(f"\n✅ Saved: {filename}")
        print(f"   File size: {file_size:,} bytes")
        print(f"   Format: {channels}-channel, {sample_rate} Hz, 16-bit WAV")
        
        return True
    
    else:
        print("❌ No audio data collected")
        return False

if __name__ == "__main__":
    success = record_16_channel_sample()
    exit(0 if success else 1)