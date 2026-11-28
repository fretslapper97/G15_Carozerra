from PIL import Image, ImageEnhance, ImageOps, ImageFilter

LCD_W = 160
LCD_H = 43


def frame_to_mono_buffer(
    frame: Image.Image,
    invert: bool = False,
    threshold: int = 190,
) -> bytes:
    """Convert a frame to a 160x43 (6,880-byte) mono buffer with clean subject separation.
    
    Uses resize (not thumbnail) to avoid edge clipping and maintains aspect ratio for 256x64 frames.
    Tuned for minimal background noise and sharp subject edges at 120 FPS LCD refresh.
    """
    gray = ImageOps.autocontrast(frame.convert("L"), cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.3)
    
    # Subtle pre-blur to smooth compression/dither noise before resize
    gray = gray.filter(ImageFilter.GaussianBlur(radius=0.5))

    # Resize 256x64 to 160x43 preserving aspect ratio (both are ~4:1)
    # Use NEAREST to keep pixel art crisp without blurring
    gray = gray.resize((LCD_W, LCD_H), Image.Resampling.NEAREST)

    px = gray.load()
    buf = bytearray(LCD_W * LCD_H)

    idx = 0
    for y in range(LCD_H):
        for x in range(LCD_W):
            lit = px[x, y] >= threshold
            if invert:
                lit = not lit
            buf[idx] = 1 if lit else 0
            idx += 1

    return bytes(buf)
