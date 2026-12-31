import usb.core
import usb.util
import time

# Brother QL-800 Vendor/Product IDs
VENDOR_ID = 0x04f9
PRODUCT_ID = 0x209b

def detect_label():
    """
    Detects the label type in the connected Brother QL-800 printer.
    Returns a dictionary with 'label_name' (str) and 'red' (bool) or None if detection fails.
    """
    dev = None
    try:
        # 1. Find printer
        dev = usb.core.find(idVendor=VENDOR_ID, idProduct=PRODUCT_ID)
        if dev is None:
            print("Printer not found via USB.")
            return None

        # 2. Detach kernel driver if active (Linux specific)
        if dev.is_kernel_driver_active(0):
            try:
                dev.detach_kernel_driver(0)
            except usb.core.USBError:
                pass

        # 3. Set configuration (lightweight attempt)
        try:
            dev.set_configuration()
        except usb.core.USBError:
            pass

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
            return None

        # 5. Invalidate (clear buffer)
        try:
            ep_out.write(b'\x00' * 100)
        except Exception:
            pass
        
        # 6. Send Status Request (ESC i S)
        cmd = b'\x1B\x69\x53'
        ep_out.write(cmd)

        # 7. Read Response (32 bytes)
        data = ep_in.read(32, timeout=2000)
        
        if len(data) >= 32:
            # Byte 10: Media Width
            # Byte 11: Media Type
            
            media_width = data[10] 
            media_type = data[11] 
            
            # Helper logic
            detected_label = None
            detected_red = False # Default to False unless we know otherwise

            # 62mm
            if media_width == 62:
                detected_label = '62'
                # 0x0A = Continuous Roll (Usually supports Red if DK-22251)
                # But typical 62mm continuous (DK-22205) is Black/White.
                # DK-22251 (Red/Black) is also 62mm continuous. 
                
                # To be safe, we disable RED unless we are sure.
                # But user's problem was "blinking red" when Red=True was sent to Black-only paper.
                # So safe default is False.
                detected_red = False
                
                if media_type == 0x0A:
                    print(f"Detected: 62mm Continuous Roll.")
                elif media_type == 0x0B:
                    print(f"Detected: 62mm Die-Cut Label.")
            
            if detected_label:
                return {'label_name': detected_label, 'red': detected_red}

        return None

    except Exception as e:
        print(f"Error detecting label: {e}")
        return None
    finally:
        if dev is not None:
            try:
                usb.util.dispose_resources(dev)
            except Exception:
                pass

