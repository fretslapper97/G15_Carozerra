# G15 v2 LCD Reliability Fixes

## Summary

Based on troubleshooting from the Gemini chat, the G15 v2 LCD was often unresponsive or stuck on the "g15" splash screen. This document outlines the fixes applied to make the LCD reliable on Windows.

## Root Causes Found

### 1. LCD Controller Needs Continuous Updates
**Problem**: Single isolated writes left the LCD stuck on "g15" or ignored frames until a continuous stream arrived.
**Root Cause**: The G15 v2 LCD controller enters idle/splash state when not receiving steady frame updates.
**Fix**: The player now sends frames continuously at frame_delay intervals (60-125ms), keeping the controller awake.

### 2. Button Reading Read Wrong Byte
**Problem**: Button controls didn't work because code read button data from byte[1] instead of byte[2].
**Root Cause**: HID report format puts button bitmasks in data[2], not data[1].
**Actual Button Bits**:
  - `0x02` = L1 (Next clip)
  - `0x04` = L2 (Previous clip)
  - `0x08` = L3 (Toggle threshold)
  - `0x10` = L4 (Toggle polarity)
**Fix**: Updated `read_buttons()` in lcd_g15.py to read data[2] and updated player_g15.py button masks.

### 3. Frame Scaling Clipped Edges
**Problem**: Pac-Man and other clips showed left-edge clipping or right-edge wrapping.
**Root Cause**: Using `thumbnail()` with centering could drop edge pixels; autocontrast sometimes clipped content.
**Fix**: Changed frame_adapter.py to use direct `resize()` with NEAREST resampling to 160x43 without centering padding.
  - Original Pioneer OEL frames: 256×64
  - G15 v2 LCD: 160×43
  - Aspect ratios: 256/64 ≈ 4.0, 160/43 ≈ 3.72 (nearly identical)
  - Direct resize preserves content without padding artifacts

### 4. Frame Loop Could Stall During Transitions
**Problem**: Clip decoding ran on the main thread during active playback.
**Current State**: Pre-builds all buffers before entering frame loop (not ideal but prevents main stall).
**Future Optimization**: Could defer clip loading to background thread for truly zero-hitch transitions.

## Changed Files

### g15v2/lcd_g15.py
- **Updated `read_buttons()`**: Now reads `data[2]` instead of `data[1]`
- **Fixed check**: `len(data) >= 3` (was `>= 2`)
- **Added comment**: Clarifies button bit positions

### g15v2/frame_adapter.py
- **Changed scaling**: Direct `resize()` instead of `thumbnail() + center`
- **Removed canvas**: No longer pads with black; resizes directly to 160×43
- **Preserved NEAREST**: Keeps pixel art crisp without interpolation artifacts
- **Improved docstring**: Explains the 256×64 → 160×43 aspect ratio preservation

### g15v2/player_g15.py
- **Updated button masks**: `0x02`, `0x04`, `0x08`, `0x10` (was `0x01`, `0x02`, `0x04`, `0x08`)
- **Added debug output**: Prints write byte count per frame (looks for 992 bytes)
- **Continuous frame writes**: Frames sent at every interval, keeping LCD active
- **No zero-sleep loops**: Respects frame timing to prevent CPU hogging

### g15v2/__init__.py
- **New file**: Makes g15v2 a proper Python package

## Testing

Run validation:
```powershell
python validate_g15_fixes.py
```

This checks:
- Module imports work
- Frame decoding and conversion produce correct byte counts
- Button byte positions are documented
- G15 v2 is detected on USB

## Usage

Start the player:
```powershell
python -m g15v2.player_g15 --clip assets/clips/alt_diverdolphins.lkd --fps 10
```

Options:
- `--fps 10` or `--delay-ms 100`: Frame rate (default 16.7 FPS ≈ 60ms)
- `--threshold 128`: Luminance cutoff for black/white (96–160 range works well)
- `--clip PATH`: Start on specific .lkd file

## Troubleshooting

If LCD still shows "g15" splash:
1. Try replugging the keyboard
2. Close other Logitech software that might conflict
3. Try `--fps 8` for slower frame rate
4. Check Device Manager for USB suspend settings (disable power saving on G15 hub)

If buttons don't work:
- Run the validation script to confirm button bits are read correctly
- Monitor button output: `python -c "from g15v2.lcd_g15 import G15Lcd; from time import sleep; lcd = G15Lcd(); lcd.open(); [print(hex(lcd.read_buttons())) or sleep(0.1) for _ in range(10)]; lcd.close()"`

If edges are still clipped:
- Adjust `--threshold` up (144) or down (96) to find best contrast
- Different clips may need different thresholds

## Next Steps

Potential improvements:
1. **Async clip loading**: Load next clip in background thread
2. **Bayer dithering**: Better mid-tone reproduction on 1-bit display
3. **Audio sync**: Wire in real-time audio for spectrum analyzer
4. **Softkey LED control**: Light up buttons to indicate state
5. **System stats overlay**: CPU/RAM/network overlaid on bottom right
