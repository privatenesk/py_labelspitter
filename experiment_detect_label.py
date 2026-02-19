import usb.core
import usb.util
import time
import sys

# Brother QL-800 Vendor/Product IDs
VENDOR_ID = 0x04f9
PRODUCT_ID = 0x209b

def detect_label():
    print(f"Looking for Brother Printer (Vendor: {hex(VENDOR_ID)}, Product: {hex(PRODUCT_ID)})...")
    
    # 1. Find printer
    dev = usb.core.find(idVendor=VENDOR_ID, idProduct=PRODUCT_ID)
    if dev is None:
        print("Printer not found. Make sure it is connected and turned on.")
        return

    print("Printer found.")

    # 2. Detach kernel driver if active (Linux specific)
    if dev.is_kernel_driver_active(0):
        try:
            print("Detaching kernel driver...")
            dev.detach_kernel_driver(0)
        except usb.core.USBError as e:
            print(f"Could not detach kernel driver: {e}")
            return

    # 3. Set configuration
    try:
        dev.set_configuration()
    except usb.core.USBError as e:
        print(f"Could not set configuration: {e}")

    # 4. Find endpoints
    cfg = dev.get_active_configuration()
    intf = cfg[(0,0)]

    ep_out = usb.util.find_descriptor(
        intf,
        custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_OUT
    )

    ep_in = usb.util.find_descriptor(
        intf,
        custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_IN
    )
    
    if not ep_out or not ep_in:
        print("Could not find USB endpoints.")
        return

    print(f"Endpoints found. OUT: {hex(ep_out.bEndpointAddress)}, IN: {hex(ep_in.bEndpointAddress)}")

    # 5. Invalidate (clear buffer)
    print("Sending invalidate command...")
    try:
        ep_out.write(b'\x00' * 100)
    except Exception as e:
        print(f"Error sending invalidate: {e}")
    
    # 6. Send Status Request (ESC i S)
    # Command: 0x1B 0x69 0x53
    cmd = b'\x1B\x69\x53'
    print("Sending status request (ESC i S)...")
    try:
        ep_out.write(cmd)
    except Exception as e:
        print(f"Error sending status request: {e}")
        return

    # 7. Read Response (32 bytes)
    print("Reading response...")
    try:
        # Try reading 32 bytes
        data = ep_in.read(32, timeout=2000)
        print(f"Received {len(data)} bytes.")
        
        # Convert to list of hex strings for easy reading
        hex_data = [f"{x:02x}" for x in data]
        print(f"Raw Data: {hex_data}")
        
        print("\nByte Analysis:")
        for i, b in enumerate(data):
            print(f"[{i:02d}] {hex(b)} ({b})")

        # --- Decode Status (Based on typical Brother QL specs) ---
        if len(data) >= 32:
            # Re-analyzing based on observation:
            # User saw: 0x3e at index 10? let's look closer.
             
            # Corrected mapping based on brother_ql/reader.py and received data
            # Byte 10: Media Width
            # Byte 11: Media Type
            
            model_code = data[4]
            media_width = data[10] 
            media_type = data[11] 
            media_length = data[12]
            error_info_1 = data[8]
            error_info_2 = data[9]
            
            print("-" * 20)
            print("DECODED STATUS (Corrected):")
            print(f"Model Code: {hex(model_code)}")
            
            type_str = "Unknown"
            if media_type == 0x0A: type_str = "Continuous Roll" # 0x0A is Continuous in some docs, Die-cut in others? reader.py says 0x0A=Continuous, 0x0B=Die-Cut
            # WAIT: brother_ql/reader.py says:
            # 0x0A: 'Continuous length tape'
            # 0x0B: 'Die-cut labels'
            # The User has 0x0A and says "Die-cut"? Or maybe they have continuous?
            # 0x3E = 62mm.
            
            # Let's trust reader.py for now: 0x0A = Continuous.
            if media_type == 0x0A: type_str = "Continuous Roll"
            elif media_type == 0x0B: type_str = "Die-Cut Labels"
            
            print(f"Media Width: {media_width} mm")
            print(f"Media Type: {hex(media_type)} ({type_str})")
            print(f"Media Length: {media_length} mm")
            print(f"Errors: {hex(error_info_1)}, {hex(error_info_2)}")
            print("-" * 20)
            
            # Heuristic for the user's setup
            if media_width == 62:
                print(f">> Detected: 62mm Width ({type_str})")
                print("Suggestion for run_server_pi.py:")
                print(f"os.environ['BROTHER_LABEL_NAME'] = '{media_width}'")
                if media_type == 0x0A:
                     print("# Note: Continuous roll detected.")
                elif media_type == 0x0B:
                     print("# Note: Die-cut label detected.")
            
        else:
            print("Received unexpected data length.")

    except usb.core.USBError as e:
        print(f"Error reading status (Timeout?): {e}")

if __name__ == "__main__":
    detect_label()
