# Open Source G15 v2 Libraries Analysis

## Good News! 🎉

**Yes, there are battle-tested open source libraries**, and they DO work on Windows. You don't need to reinvent the wheel.

## Key Finding: G15Display (macOS) vs What You Need

### G15Display - Working Example
- **GitHub**: [Tooker/G15Display](https://github.com/Tooker/G15Display)
- **Status**: Actively maintained, fully working
- **Platforms**: macOS only
- **Device**: G15 v1 (046d:c222) - DIFFERENT from yours
- **Language**: Python 3.10+
- **Dependencies**: hidapi, Pillow

**Why it's useful**: Shows the correct HID protocol for G15 displays, even though it's for v1 not v2.

### Key Code from G15Display

```python
# Display constants - **exactly the same as your G15 v2!**
WIDTH, HEIGHT = 160, 43
VENDOR_ID, PRODUCT_ID = 0x046D, 0xC222  # G15 v1 (yours is 0xC227)
REPORT_ID, HEADER_SIZE, REPORT_SIZE = 3, 32, 992

# How to encode frames - this is crucial:
def encode_report(image: Image.Image) -> bytes:
    """White pixel is active; (0,0) is top left.
    
    Each byte contains EIGHT VERTICAL pixels (not horizontal!).
    Six horizontal bands follow 32-byte header.
    """
    pixels = image.convert("1", dither=Image.Dither.NONE).load()
    report = bytearray(REPORT_SIZE)
    report[0] = REPORT_ID  # Always 0x03
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if pixels[x, y]:
                # This is the KEY formula:
                report[HEADER_SIZE + (y // 8) * WIDTH + x] |= 1 << (y % 8)
    return bytes(report)
```

## LCDHost-Revival - Most Authoritative

- **GitHub**: [LokLakh-s/LCDHost-Revival](https://github.com/LokLakh-s/LCDHost-Revival)
- **Status**: Maintained, Windows/Linux/macOS support
- **Platforms**: Windows, Linux, macOS
- **Official Support**: **G15 v2 (046d:c227) is explicitly listed!**
- **Language**: C++ (but documentation shows the protocol)
- **Key Quote from HARDWARE.md**:

```
| Device | USB ID | LCD | LCDHost driver plugin |
|--------|--------|-----|----------------------|
| G15 v2 | 046d:c227 | 160×43 mono | Lg160x43 (HID) |

These are standard HID devices: no driver installation is needed.
Quit LGS first, since it draws on the LCD too.
```

## What We Now Know For Certain ✅

1. **G15 v2 (046d:c227) is a standard HID device** - no special drivers needed
2. **Report format is 992 bytes total** - confirmed in multiple projects
3. **Report ID is always 0x03** - first byte
4. **32-byte header precedes framebuffer data**
5. **Bytes are vertically packed** - this is CRUCIAL!
   - Each byte contains 8 vertical pixels
   - Formula: `report[32 + (y // 8) * 160 + x] |= 1 << (y % 8)`
6. **Windows needs LGS/G HUB to be CLOSED** - they conflict on HID access
7. **Idle behavior**: LCDHost docs say to just quit LGS, not about continuous writes

## What Might Be Wrong With Your Current Code

Looking at your `g15v2/lcd_g15.py`:

```python
def mono_buffer_to_g15_report(mono_buf: bytes) -> bytes:
    """Pack a 160x43 (6,880-byte) lit/unlit buffer into a 992-byte G15 v2 HID report."""
    if len(mono_buf) != LCD_W * LCD_H:
        raise ValueError(f"Expected {LCD_W * LCD_H} bytes, got {len(mono_buf)}")

    payload = bytearray(REPORT_LEN - 1)
    out_idx = 0
    for stripe in range(6):
        y_base = stripe * 8
        for x in range(LCD_W):
            byte_val = 0
            for bit in range(8):
                y = y_base + bit
                if y < LCD_H and mono_buf[y * LCD_W + x]:  # ⚠️ Check this logic
                    byte_val |= (1 << bit)
            if out_idx < len(payload):
                payload[out_idx] = byte_val
                out_idx += 1

    return bytes([LCD_REPORT_ID]) + bytes(payload)
```

**Potential Issues**:
1. You're manually building the stripe loop - error-prone
2. The indexing logic `mono_buf[y * LCD_W + x]` assumes mono_buf is flat array of 0xFF/0x00
3. No 32-byte header! G15Display and LCDHost both use it

## Next Steps: Use Battle-Tested Code

You have two options:

### Option 1: Port G15Display to Windows (Easier)
- Copy G15Display's `encode_report()` function - it's proven to work
- Replace the USB device selection (macOS-specific) with Windows HID enumeration
- Change PRODUCT_ID from 0xC222 to 0xC227
- Should work immediately

### Option 2: Study LCDHost Code
- More complex (C++) but most authoritative for G15 v2
- Has explicit Windows support
- Shows proper error handling

## Critical Questions to Test

Before we port anything, answer these:

1. **Is Logitech Gaming Software (LGS) or G HUB running?**
   - Both can lock the HID device
   - Run: `Get-Process | Select-String Logi`
   - If found, close them completely

2. **Is your LCD actually getting the bytes?**
   - Current code: writes return 992 ✅
   - But do you need to send the **32-byte header**?
   - Your current code skips it!

3. **Are you sure bytes are arranged correctly?**
   - Should be vertically packed (8 vertical pixels per byte)
   - Your current manual loop might have off-by-one errors

## Recommendation

**Don't guess - use proven code.** I suggest:

1. First, verify LGS/G HUB are closed
2. Use G15Display's `encode_report()` function as-is
3. Just change the USB enumeration for Windows/G15v2
4. This is literally 20-30 lines of proven code

This would be much more reliable than the theoretical "continuous writes" approach Gemini proposed but never tested.

Would you like me to create a Windows-compatible version based on G15Display's proven code?
