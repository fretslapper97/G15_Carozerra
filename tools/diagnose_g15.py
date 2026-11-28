#!/usr/bin/env python
"""Diagnose G15 v2 HID device and check for conflicts."""

import sys
import subprocess
import hid

print("="*70)
print("G15 v2 HID DIAGNOSTIC REPORT")
print("="*70)

# Check for conflicting software
print("\n[1] Checking for conflicting Logitech software...")
try:
    result = subprocess.run(
        ["tasklist", "/V", "/FO", "CSV"],
        capture_output=True,
        text=True,
        timeout=5
    )
    
    processes = result.stdout.lower()
    conflicts = []
    
    for name in ["logi", "g15", "gaming", "hub"]:
        if name in processes:
            conflicts.append(name)
    
    if conflicts:
        print(f"    WARNING: Found potential conflicts: {conflicts}")
        print("    ACTION: Close Logitech Gaming Software, G HUB, and any G15 applets")
        print("    Then run this diagnostic again")
    else:
        print("    OK: No Logitech software detected")
except Exception as e:
    print(f"    ERROR checking processes: {e}")

# Check G15 v2 HID device
print("\n[2] Enumerating HID devices (046d:c227)...")
devices = hid.enumerate(0x046d, 0xc227)

if not devices:
    print("    ERROR: No G15 v2 devices found!")
    print("    - Check USB connection")
    print("    - Try replugging the keyboard")
    sys.exit(1)

print(f"    Found {len(devices)} HID interface(s):")
for i, dev in enumerate(devices):
    print(f"\n    Interface {i}:")
    print(f"      Product: {dev.get('product_string', 'Unknown')}")
    print(f"      Vendor ID: 0x{dev.get('vendor_id', 0):04x}")
    print(f"      Product ID: 0x{dev.get('product_id', 0):04x}")
    print(f"      Interface: {dev.get('interface_number')}")
    print(f"      Usage Page: 0x{dev.get('usage_page', 0):04x}")
    print(f"      Usage: 0x{dev.get('usage', 0):04x}")
    print(f"      Path: {dev.get('path', 'Unknown')}")

# Try to open and test write
print("\n[3] Testing HID write capability...")
try:
    dev = hid.device()
    dev.open_path(devices[0]["path"])
    print("    OK: Device opened successfully")
    
    # Send a test report (alternating pattern)
    test_report = bytearray(992)
    test_report[0] = 0x03  # Report ID
    for i in range(32, len(test_report)):
        test_report[i] = 0xAA if i % 2 == 0 else 0x55
    
    written = dev.write(bytes(test_report))
    if written == 992:
        print(f"    OK: Write succeeded ({written} bytes)")
        print("    INFO: Check if LCD shows checkerboard pattern")
    else:
        print(f"    WARNING: Write returned {written} bytes (expected 992)")
    
    dev.close()
except Exception as e:
    print(f"    ERROR: Failed to write: {e}")
    sys.exit(1)

# Check frame encoding
print("\n[4] Testing frame encoding...")
try:
    from PIL import Image
    from g15v2.frame_adapter import frame_to_mono_buffer
    
    # Create a test pattern
    test_img = Image.new('RGB', (256, 64), color='black')
    buf = frame_to_mono_buffer(test_img, invert=False, threshold=128)
    
    if len(buf) == 160 * 43:
        print(f"    OK: Frame adapter produces {len(buf)} bytes")
        print(f"    Non-zero bytes: {sum(1 for b in buf if b)}")
    else:
        print(f"    ERROR: Frame adapter wrong size: {len(buf)} != {160*43}")
except Exception as e:
    print(f"    ERROR: Frame encoding failed: {e}")

print("\n" + "="*70)
print("DIAGNOSIS COMPLETE")
print("="*70)
print("""
Next steps:
1. If any errors above, resolve them before continuing
2. If LCD still shows "g15" splash, the issue is likely:
   a) The 32-byte header is missing from reports
   b) Bytes aren't vertically packed correctly
   c) Wrong HID interface selected
3. See OPENSOURCE_LIBRARIES_ANALYSIS.md for working code examples
""")
