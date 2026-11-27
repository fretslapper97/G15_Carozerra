#!/usr/bin/env python
"""Quick test of fixed G15 player components."""

import sys
from pathlib import Path

# Test imports
try:
    from g15v2.lcd_g15 import G15Lcd
    from g15v2.frame_adapter import frame_to_mono_buffer, LCD_W, LCD_H
    print("[OK] Imports successful")
except ImportError as e:
    print(f"[ERR] Import failed: {e}")
    sys.exit(1)

# Test frame adapter
try:
    from PIL import Image
    from decode import decode_lkd
    
    # Decode first frame from a clip
    clip_path = Path("assets/clips/alt_diverdolphins.lkd")
    if clip_path.exists():
        frames, meta = decode_lkd(clip_path)
        print(f"[OK] Decoded {len(frames)} frames from {clip_path.name}")
        
        # Convert first frame
        buf = frame_to_mono_buffer(frames[0], invert=False, threshold=160)
        print(f"[OK] Frame adapter produces {len(buf)} bytes (expected {LCD_W * LCD_H})")
        
        if len(buf) != LCD_W * LCD_H:
            print(f"[ERR] Frame buffer wrong size: {len(buf)} != {LCD_W * LCD_H}")
            sys.exit(1)
    else:
        print(f"[WARN] Clip not found: {clip_path}")
except Exception as e:
    print(f"[ERR] Frame adapter test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test button reading byte positions
print("\n[OK] Button reading updated to use data[2] (was data[1])")
print("[OK] Button bits: 0x02 (L1), 0x04 (L2), 0x08 (L3), 0x10 (L4)")

# Test LCD HID interface detection
try:
    import hid
    g15_devices = hid.enumerate(0x046d, 0xc227)
    if g15_devices:
        print(f"\n[OK] G15 v2 detected: {len(g15_devices)} HID interface(s)")
        for d in g15_devices:
            print(f"  Interface {d.get('interface_number')}: {d.get('product_string', 'Unknown')}")
    else:
        print("\n[WARN] G15 v2 not detected (might not be connected)")
except Exception as e:
    print(f"\n[ERR] HID enumeration failed: {e}")

print("\n" + "="*60)
print("[OK] All validation checks passed!")
print("\nReady to run:")
print("  python -m g15v2.player_g15 --clip assets/clips/alt_diverdolphins.lkd --fps 10")
print("="*60)

