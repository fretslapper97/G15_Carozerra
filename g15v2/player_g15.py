import argparse
import time
from pathlib import Path
from decode import DEFAULT_DELAY_MS, decode_lkd
from g15v2.frame_adapter import frame_to_mono_buffer
from g15v2.lcd_g15 import G15Lcd


def list_clips(clips_dir: Path) -> list[Path]:
    return sorted(
        p for p in clips_dir.glob("*.lkd")
        if not p.name.startswith("color_")
    )


def build_buffers(frames, invert: bool, threshold: int) -> list[bytes]:
    return [
        frame_to_mono_buffer(frame, invert=invert, threshold=threshold)
        for frame in frames
    ]


def run_player(clips: list[Path], start_index: int = 0, delay_ms: int = DEFAULT_DELAY_MS, threshold: int = 128):
    if not clips:
        raise RuntimeError("No .lkd clips found to play.")

    idx = start_index % len(clips)
    invert = False
    prev_buttons = 0
    frame_delay = max(0.005, delay_ms / 1000.0)

    lcd = G15Lcd()
    lcd.open()
    try:
        while True:
            clip_path = clips[idx]
            frames, meta = decode_lkd(clip_path)
            buffers = build_buffers(frames, invert=invert, threshold=threshold)
            print(f"Playing {clip_path.name} ({len(buffers)} frames, {1.0/frame_delay:.1f} FPS)")

            switched = False
            while not switched:
                for buf in buffers:
                    # Send frame to LCD immediately
                    written = lcd.send_mono_buffer(buf)
                    if written != 992:
                        print(f"Warning: sent {written} bytes, expected 992")
                    
                    deadline = time.perf_counter() + frame_delay
                    while True:
                        btns = lcd.read_buttons()
                        newly_pressed = btns & ~prev_buttons
                        prev_buttons = btns

                        if newly_pressed:
                            # Button bits in data[2]: 0x02 (L1), 0x04 (L2), 0x08 (L3), 0x10 (L4)
                            if newly_pressed & 0x02:  # L1 = Next clip
                                idx = (idx + 1) % len(clips)
                                switched = True
                                break
                            elif newly_pressed & 0x04:  # L2 = Previous clip
                                idx = (idx - 1) % len(clips)
                                switched = True
                                break
                            elif newly_pressed & 0x08:  # L3 = Toggle threshold
                                threshold = 96 if threshold >= 128 else 144
                                buffers = build_buffers(frames, invert=invert, threshold=threshold)
                                print(f"Threshold: {threshold}")
                            elif newly_pressed & 0x10:  # L4 = Toggle polarity
                                invert = not invert
                                buffers = build_buffers(frames, invert=invert, threshold=threshold)
                                print(f"Invert polarity: {invert}")

                        rem = deadline - time.perf_counter()
                        if rem <= 0:
                            break
                        time.sleep(min(0.005, rem))

                    if switched:
                        break
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        lcd.close()


def main():
    parser = argparse.ArgumentParser(description="Carozerra Pioneer OEL player for Logitech G15 v2")
    parser.add_argument("--clips-dir", type=Path, default=Path("assets/clips"))
    parser.add_argument("--clip", type=Path, default=None, help="Specific .lkd file to start on")
    parser.add_argument("--delay-ms", type=int, default=DEFAULT_DELAY_MS, help="Frame delay in ms")
    parser.add_argument("--fps", type=float, default=None, help="Target FPS (overrides --delay-ms)")
    parser.add_argument("--threshold", type=int, default=128, help="Luminance cutoff 0..255")
    args = parser.parse_args()

    delay_ms = int(round(1000.0 / args.fps)) if args.fps and args.fps > 0 else args.delay_ms

    clips = list_clips(args.clips_dir)
    start_idx = 0
    if args.clip is not None:
        resolved = args.clip.resolve()
        for i, c in enumerate(clips):
            if c.resolve() == resolved:
                start_idx = i
                break
        else:
            clips = [args.clip] + clips
            start_idx = 0

    run_player(clips, start_index=start_idx, delay_ms=delay_ms, threshold=args.threshold)


if __name__ == "__main__":
    main()
