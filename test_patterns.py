#!/usr/bin/env python
"""Visual test patterns for G15 v2 LCD."""

import time
from g15v2.frame_adapter import LCD_W, LCD_H
from g15v2.lcd_g15 import G15Lcd

print("G15 v2 LCD Visual Test Patterns")
print("================================\n")

lcd = G15Lcd()
lcd.open()

try:
    # Test 1: All ON (white screen)
    print("1. All-ON pattern (white screen)...")
    buf_on = bytes([0xFF] * (LCD_W * LCD_H))
    result = lcd.send_mono_buffer(buf_on)
    print(f"   Written: {result} bytes")
    time.sleep(2)
    
    # Test 2: All OFF (black screen)
    print("2. All-OFF pattern (black screen)...")
    buf_off = bytes([0x00] * (LCD_W * LCD_H))
    result = lcd.send_mono_buffer(buf_off)
    print(f"   Written: {result} bytes")
    time.sleep(2)
    
    # Test 3: Checkerboard
    print("3. Checkerboard pattern...")
    buf_check = bytes([0xAA if (y + x) % 2 == 0 else 0x55 for y in range(LCD_H) for x in range(LCD_W)])
    result = lcd.send_mono_buffer(buf_check)
    print(f"   Written: {result} bytes")
    time.sleep(2)
    
    # Test 4: Vertical stripes
    print("4. Vertical stripes...")
    buf_vstripe = bytes([0xFF if (x % 2 == 0) else 0x00 for y in range(LCD_H) for x in range(LCD_W)])
    result = lcd.send_mono_buffer(buf_vstripe)
    print(f"   Written: {result} bytes")
    time.sleep(2)
    
    # Test 5: Horizontal stripes
    print("5. Horizontal stripes...")
    buf_hstripe = bytes([0xFF if (y % 2 == 0) else 0x00 for y in range(LCD_H) for x in range(LCD_W)])
    result = lcd.send_mono_buffer(buf_hstripe)
    print(f"   Written: {result} bytes")
    time.sleep(2)
    
    # Test 6: Border
    print("6. Border pattern...")
    buf_border = bytearray(LCD_W * LCD_H)
    # Top/bottom
    for x in range(LCD_W):
        buf_border[0 * LCD_W + x] = 0xFF
        buf_border[(LCD_H-1) * LCD_W + x] = 0xFF
    # Left/right
    for y in range(LCD_H):
        buf_border[y * LCD_W + 0] = 0xFF
        buf_border[y * LCD_W + (LCD_W-1)] = 0xFF
    result = lcd.send_mono_buffer(bytes(buf_border))
    print(f"   Written: {result} bytes")
    time.sleep(2)
    
    # Clear
    print("7. Clearing display...")
    result = lcd.send_mono_buffer(buf_off)
    print(f"   Written: {result} bytes")
    
    print("\nAll tests complete!")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    lcd.close()
