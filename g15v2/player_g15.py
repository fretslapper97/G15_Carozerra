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


def run_player(clips: list[Path], start_index: int = 0, delay_ms: int = DEFAULT_DELAY_MS, threshold: int = 128, lcd_fps: float = 90):
    if not clips:
        raise RuntimeError("No .lkd clips found to play.")

    idx = start_index % len(clips)
    invert = False
    prev_buttons = 0
    
    # LCD refresh target (keeps temporal dithering smooth even when animation is slower)
    lcd_refresh_interval = 1.0 / lcd_fps

    # Cache buffers by (threshold, invert) to avoid expensive rebuilds
    buffer_cache = {}

    lcd = G15Lcd()
    lcd.open()
    try:
        while True:
            clip_path = clips[idx]
            frames, meta = decode_lkd(clip_path)
            buffer_cache.clear()  # Reset cache when switching clips
            buffers = build_buffers(frames, invert=invert, threshold=threshold)
            buffer_cache[(threshold, invert)] = buffers
            
            # Use per-frame delays from metadata, or fall back to --delay-ms or default
            # Animation playback speed is controlled by frame delays, NOT by LCD refresh rate
            if meta.get("delays"):
                frame_delays = meta["delays"]
            else:
                frame_delays = [delay_ms] * len(frames)
            frame_delays = [max(5, d) for d in frame_delays]  # Clamp to >= 5ms
            
            avg_frame_time = sum(frame_delays) / len(frame_delays) / 1000.0
            avg_fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 60
            print(f"Playing {clip_path.name} ({len(buffers)} frames, {avg_fps:.1f} FPS animation, {lcd_fps:.0f} FPS LCD)")

            switched = False
            frame_idx = 0
            frame_deadline = time.perf_counter() + frame_delays[0] / 1000.0
            lcd_deadline = time.perf_counter() + lcd_refresh_interval
            
            while not switched:
                now = time.perf_counter()
                
                # Advance animation frame if its deadline has passed
                if now >= frame_deadline:
                    frame_idx = (frame_idx + 1) % len(buffers)
                    frame_deadline = now + frame_delays[frame_idx] / 1000.0
                
                # Refresh LCD if its deadline has passed (keeps display smooth)
                if now >= lcd_deadline:
                    written = lcd.send_mono_buffer(buffers[frame_idx])
                    if written != 992:
                        print(f"Warning: sent {written} bytes, expected 992")
                    lcd_deadline = now + lcd_refresh_interval
                
                # Poll buttons (responsive and non-blocking)
                btns = lcd.read_buttons()
                newly_pressed = btns & ~prev_buttons
                prev_buttons = btns

                if newly_pressed:
                    # Button bits in data[2]: 0x02 (L1), 0x04 (L2), 0x08 (L3), 0x10 (L4), 0x80 (Menu)
                    if newly_pressed & 0x02:  # L1 = Previous clip
                        idx = (idx - 1) % len(clips)
                        switched = True
                        print(f"[L1] Previous clip")
                        break
                    elif newly_pressed & 0x04:  # L2 = Next clip
                        idx = (idx + 1) % len(clips)
                        switched = True
                        print(f"[L2] Next clip")
                        break
                    elif newly_pressed & 0x08:  # L3 = Toggle threshold (with caching)
                        threshold = 96 if threshold >= 128 else 144
                        cache_key = (threshold, invert)
                        if cache_key not in buffer_cache:
                            buffer_cache[cache_key] = build_buffers(frames, invert=invert, threshold=threshold)
                        buffers = buffer_cache[cache_key]
                        print(f"[L3] Threshold: {threshold}")
                    elif newly_pressed & 0x10:  # L4 = Toggle polarity (with caching)
                        invert = not invert
                        cache_key = (threshold, invert)
                        if cache_key not in buffer_cache:
                            buffer_cache[cache_key] = build_buffers(frames, invert=invert, threshold=threshold)
                        buffers = buffer_cache[cache_key]
                        print(f"[L4] Invert polarity: {invert}")
                    elif newly_pressed & 0x80:  # Menu/Circle button = Reset to defaults
                        threshold = 128
                        invert = False
                        cache_key = (threshold, invert)
                        if cache_key not in buffer_cache:
                            buffer_cache[cache_key] = build_buffers(frames, invert=invert, threshold=threshold)
                        buffers = buffer_cache[cache_key]
                        print(f"[MENU] Reset to defaults (threshold=128, invert=False)")

                # Sleep briefly to avoid busy-waiting (let scheduler run other tasks)
                next_deadline = min(frame_deadline, lcd_deadline)
                sleep_time = next_deadline - time.perf_counter()
                if sleep_time > 0.001:
                    time.sleep(0.001)  # Yield but wake frequently for button responsiveness
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        lcd.close()


def main():
    parser = argparse.ArgumentParser(description="Carozerra Pioneer OEL player for Logitech G15 v2")
    parser.add_argument("--clips-dir", type=Path, default=Path("assets/clips"))
    parser.add_argument("--clip", type=Path, default=None, help="Specific .lkd file to start on")
    parser.add_argument("--delay-ms", type=int, default=80, help="Frame delay in ms (default 80 for optimal speed)")
    parser.add_argument("--fps", type=float, default=None, help="LCD refresh rate in FPS (animation speed from .lkd metadata)")
    parser.add_argument("--threshold", type=int, default=128, help="Luminance cutoff 0..255")
    args = parser.parse_args()

    # Animation speed: use --delay-ms (default 60ms, ~16.7 FPS)
    # LCD refresh rate: use --fps (default 90 FPS)
    # These are now completely independent
    delay_ms = args.delay_ms
    lcd_fps = args.fps if args.fps and args.fps > 0 else 90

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

    run_player(clips, start_index=start_idx, delay_ms=delay_ms, threshold=args.threshold, lcd_fps=lcd_fps)


if __name__ == "__main__":
    main()
