# Brother QL-800 Printing Setup

This project contains a Python script `print_label.py` to print labels on a Brother QL-800 using USB.

## Prerequisites

You need Python 3 installed.

## Dependencies

Install the required Python packages:

```bash
pip install brother_ql pillow pyusb
```

## OS Specific Setup

### MacOS

On MacOS, `pyusb` requires `libusb`. You can install it using Homebrew:

```bash
brew install libusb
```

### Raspberry Pi (Linux)

1.  **Install libusb**:
    ```bash
    sudo apt-get update
    sudo apt-get install libusb-1.0-0-dev
    ```

2.  **Permissions**:
    By default, regular users might not have permission to access the USB printer device.
    
    **Option A (Temporary):** Run with sudo
    ```bash
    sudo python3 print_label.py "Hello Pi"
    ```

    **Option B (Permanent):** Add udev rule
    Create a file `/etc/udev/rules.d/99-brother-printer.rules` with the following content (check your Product ID via `lsusb`, usually 0x209b for QL-800):
    ```
    SUBSYSTEM=="usb", ATTR{idVendor}=="04f9", ATTR{idProduct}=="209b", MODE="0666"
    ```
    Then reload rules:
    ```bash
    sudo udevadm control --reload-rules
    sudo udevadm trigger
    ```

## Usage

**1. Identify your printer:**

Connect the printer via USB and ensure it is turned on.

**2. Run the script:**

Print "Hello World":
```bash
python3 print_label.py
```

Print custom text:
```bash
python3 print_label.py "Success!"
```

**Dry Run (Test without printing):**
This generates an `output.bin` file containing the printer commands.
```bash
python3 print_label.py --dry-run
```

## Troubleshooting

- **Printer not found**:
    - Ensure USB is connected.
    - Check the Device ID. Run `lsusb` (Linux) or `system_profiler SPUSBDataType` (Mac) to find the Vendor ID (0x04f9) and Product ID. 
    - Update the `--printer` argument if different:
      ```bash
      python3 print_label.py --printer usb://0x04f9:0x1234
      ```
- **"Entity not found" error**: Often relates to `libusb` dynamic library not being found or permissions issues. Ensure `libusb` is installed.
