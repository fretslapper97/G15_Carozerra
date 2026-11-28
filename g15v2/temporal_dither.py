"""Temporal dithering: generate multiple dither patterns that cycle at high FPS
to create the illusion of grayscale on a 1-bit monochrome display.

At 90 FPS, cycling through 4-5 dither variants makes ~16 FPS source content
appear smooth with apparent 4-shade grayscale.
"""

import numpy as np
from PIL import Image
from g15v2.frame_adapter import frame_to_mono_buffer, LCD_W, LCD_H


# Bayer matrix for ordered dithering (4x4)
BAYER_4X4 = np.array([
    [0,   8,  2,  10],
    [12,  4,  14, 6],
    [3,   11, 1,  9],
    [15,  7,  13, 5]
], dtype=np.uint8) * 16  # Scale to 0-255 range


def generate_temporal_dither_sequence(
    frame: Image.Image,
    num_phases: int = 4,
    contrast_boost: float = 1.2
) -> list[bytes]:
    """Generate multiple dithered mono buffers from one frame.
    
    When these are cycled through at 90 FPS, the temporal integration
    creates the illusion of grayscale shades.
    
    Args:
        frame: PIL Image (any size/mode, will be resized to 160x43)
        num_phases: Number of dither phases to generate (4-5 recommended)
        contrast_boost: Multiply contrast before dithering (default 1.2)
    
    Returns:
        List of mono buffers (bytes) to cycle through
    """
    # Convert to grayscale and boost contrast
    gray = frame.convert("L")
    if contrast_boost != 1.0:
        gray = Image.eval(gray, lambda x: int(np.clip(x * contrast_boost, 0, 255)))
    
    # Resize to LCD dimensions
    gray = gray.resize((LCD_W, LCD_H), Image.Resampling.LANCZOS)
    
    # Convert to numpy for fast processing
    gray_array = np.array(gray, dtype=np.float32)
    
    # Tile Bayer matrix across the image
    bayer_tiled = np.tile(BAYER_4X4, (LCD_H // 4 + 1, LCD_W // 4 + 1))
    bayer_tiled = bayer_tiled[:LCD_H, :LCD_W]
    
    # Generate dither phases by shifting the threshold
    dither_phases = []
    for phase in range(num_phases):
        # Shift threshold to create temporal variation
        threshold = (phase + 1) * (256 / (num_phases + 1))
        
        # Apply ordered dithering: pixel > (bayer + threshold - 128)?
        dithered = gray_array > (bayer_tiled + threshold - 128)
        
        # Convert to mono buffer (uint8: 0 or 1)
        mono_buf = dithered.astype(np.uint8).tobytes()
        dither_phases.append(mono_buf)
    
    return dither_phases


def frame_to_temporal_dither_buffers(
    frame: Image.Image,
    num_phases: int = 4,
    threshold: int = 128,
    contrast_boost: float = 1.2
) -> list[bytes]:
    """Convenience wrapper: takes a PIL frame and returns temporal dither sequence.
    
    Usage:
        buffers = frame_to_temporal_dither_buffers(frame, num_phases=5)
        # In main loop, cycle through buffers at 90 FPS
        for buf in buffers:
            lcd.send_mono_buffer(buf)
    """
    return generate_temporal_dither_sequence(frame, num_phases, contrast_boost)
