"""Demo: 90 FPS temporal dithering for grayscale simulation on G15 LCD.

Run with a clip to see temporal dithering in action:
    python tools/demo_temporal_dither.py --clip assets/clips/alt_airship.lkd
"""

import sys
import time
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from decode import decode_lkd
from g15v2.lcd_g15 import G15Lcd
from g15v2.temporal_dither import frame_to_temporal_dither_buffers


def main():
    parser = argparse.ArgumentParser(description="Temporal dithering demo")
    parser.add_argument("--clip", type=Path, default=Path("assets/clips/alt_airship.lkd"),
                        help="Path to .lkd clip")
    parser.add_argument("--phases", type=int, default=5,
                        help="Number of dither phases (4-5 recommended)")
    parser.add_argument("--fps", type=float, default=90,
                        help="Target FPS for LCD refresh")
    args = parser.parse_args()

    if not args.clip.exists():
        print(f"Clip not found: {args.clip}")
        return 1

    # Decode the clip
    print(f"[*] Decoding {args.clip.name}...")
    frames, meta = decode_lkd(args.clip)
    print(f"[OK] Decoded {len(frames)} frames")

    # Generate temporal dither phases for each frame
    print(f"[*] Generating {args.phases}-phase temporal dither for each frame...")
    dither_sequences = []
    for i, frame in enumerate(frames):
        seq = frame_to_temporal_dither_buffers(frame, num_phases=args.phases)
        dither_sequences.append(seq)
        if i % 10 == 0:
            print(f"  [{i}/{len(frames)}]")

    # Open LCD and play
    print(f"[*] Opening G15 LCD...")
    lcd = G15Lcd()
    try:
        lcd.open()
    except RuntimeError as e:
        print(f"[ERROR] {e}")
        return 1

    print(f"[*] Playing with {args.fps} FPS temporal dithering...")
    print(f"    Press Ctrl+C to stop")
    
    frame_idx = 0
    phase_idx = 0
    frame_delay = 1.0 / args.fps
    
    try:
        while True:
            dither_sequence = dither_sequences[frame_idx % len(dither_sequences)]
            buf = dither_sequence[phase_idx % len(dither_sequence)]
            
            # Send to LCD
            lcd.send_mono_buffer(buf)
            
            # Advance phase
            phase_idx += 1
            if phase_idx >= len(dither_sequence):
                phase_idx = 0
                frame_idx += 1
            
            # Maintain target FPS
            time.sleep(frame_delay)
    
    except KeyboardInterrupt:
        print("\n[*] Stopped")
    finally:
        lcd.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
