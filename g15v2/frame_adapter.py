import numpy as np
from PIL import Image, ImageEnhance, ImageOps, ImageFilter

LCD_W = 160
LCD_H = 43


# Bayer matrix for ordered dithering (4x4)
BAYER_4X4 = np.array([
    [0,   8,  2,  10],
    [12,  4,  14, 6],
    [3,   11, 1,  9],
    [15,  7,  13, 5]
], dtype=np.uint8) * 16  # Scale to 0-255 range


def frame_to_mono_buffer(
    frame: Image.Image,
    invert: bool = False,
    threshold: int = 190,
    use_dither: bool = True,
) -> bytes:
    """Convert a frame to a 160x43 (6,880-byte) mono buffer with clean subject separation.
    
    Uses resize (not thumbnail) to avoid edge clipping and maintains aspect ratio for 256x64 frames.
    Tuned for minimal background noise and sharp subject edges at 120 FPS LCD refresh.
    
    Args:
        frame: PIL Image (any size/mode, will be resized to 160x43)
        invert: Flip lit/dark (white becomes black, vice versa)
        threshold: Luminance cutoff 0..255 (higher = more black, less lit)
        use_dither: Apply Bayer ordered dithering to break up mid-tone gradients
    """
    gray = ImageOps.autocontrast(frame.convert("L"), cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.3)
    
    # Subtle pre-blur to smooth compression/dither noise before resize
    gray = gray.filter(ImageFilter.GaussianBlur(radius=0.5))

    # Resize 256x64 to 160x43 preserving aspect ratio (both are ~4:1)
    # Use NEAREST to keep pixel art crisp without blurring
    gray = gray.resize((LCD_W, LCD_H), Image.Resampling.NEAREST)

    # Convert to numpy for fast processing
    gray_array = np.array(gray, dtype=np.float32)
    
    buf = bytearray(LCD_W * LCD_H)

    if use_dither:
        # Bayer ordered dithering: break mid-tone gradients into fine dot patterns
        bayer_tiled = np.tile(BAYER_4X4, (LCD_H // 4 + 1, LCD_W // 4 + 1))
        bayer_tiled = bayer_tiled[:LCD_H, :LCD_W]
        
        # Pixel is lit if gray >= (threshold - bayer_offset)
        # Bayer offset ranges 0-255, shifting the effective threshold spatially
        lit = gray_array >= (threshold - bayer_tiled)
    else:
        # Simple threshold without dithering
        lit = gray_array >= threshold

    if invert:
        lit = ~lit
    
    buf[:] = (lit.astype(np.uint8) * 0xFF).tobytes()
    return bytes(buf)
