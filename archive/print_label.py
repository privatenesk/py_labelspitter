
import io
import sys
import argparse
from PIL import Image, ImageDraw, ImageFont
from brother_ql.conversion import convert
from brother_ql.backends.helpers import send
from brother_ql.raster import BrotherQLRaster

def create_image(text="Hello World", color="black"):
    """
    Creates a simple image with the given text.
    For generic 62mm wide labels:
    Width is usually close to 696 pixels for 62mm labels (at 300dpi).
    """
    # 62mm width corresponds to ~696 dots printable width
    # Let's create a label that is approx 62mm x 25mm (1 inch)
    # 300 dpi -> ~300 pixels high
    
    img_width = 696
    img_height = 300
    
    # Create a white background image
    im = Image.new('RGB', (img_width, img_height), 'white')
    draw = ImageDraw.Draw(im)
    
    # Try to load a font, fall back to default if necessary
    try:
        # On Mac, Arial is usually available. On Pi, might need DejaVuSans.
        font = ImageFont.truetype("Arial.ttf", 60)
    except IOError:
        try:
             font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        except IOError:
            font = ImageFont.load_default()
            print("Warning: Could not load requested font. Using default.")

    # Calculate text position (centered)
    if hasattr(draw, 'textbbox'):
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        text_w = right - left
        text_h = bottom - top
    else:
         text_w, text_h = draw.textsize(text, font=font)

    x = (img_width - text_w) / 2
    y = (img_height - text_h) / 2
    
    # Draw text in requested color
    draw.text((x, y), text, fill=color, font=font)
    
    return im

def print_label(text="Hello World", printer_identifier='usb://0x04f9:0x209b', model='QL-800', label_size='62red', red=False, dry_run=False):
    """
    Converts and sends the image to the printer.
    
    :param text: Text to print
    :param printer_identifier: 'usb://0x04f9:0x209b' (common for QL-800) or '/dev/usb/lp0' (linux)
    :param model: 'QL-800'
    :param label_size: '62red' for DK-22251 (Black/Red), '62' for normal.
    :param red: If True, prints text in red.
    :param dry_run: If True, does not print, just generates instructions.
    """
    
    color = 'red' if red else 'black'
    im = create_image(text, color=color)
    
    qlr = BrotherQLRaster(model)
    qlr.exception_on_warning = True
    
    print(f"Generating label instructions: Model={model}, Size={label_size}, Color={color}")

    instructions = convert(
        qlr=qlr, 
        images=[im], 
        label=label_size,
        cut=True,
        dither=False
    )

    if dry_run:
        print(f"Dry run: Generated {len(instructions)} bytes of instructions.")
        filename = 'output_red.bin' if red else 'output_black.bin'
        with open(filename, 'wb') as f:
            f.write(instructions)
        print(f"Written to {filename}")
        return

    print(f"Sending to printer: {printer_identifier}")
    send(
        instructions=instructions, 
        printer_identifier=printer_identifier, 
        backend_identifier='pyusb', 
        blocking=True
    )
    print("Done.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Print a label on Brother QL-800')
    parser.add_argument('text', nargs='?', default="Hello World", help='Text to print')
    parser.add_argument('--dry-run', action='store_true', help='Generate bin file instead of printing')
    parser.add_argument('--model', default='QL-800', help='Printer model (default: QL-800)')
    # Default to 62red as requested by user, but allow override
    parser.add_argument('--size', default='62red', help="Label size (default: '62red' for DK-22251)")
    parser.add_argument('--red', action='store_true', help='Print text in red')
    parser.add_argument('--printer', default='usb://0x04f9:0x209b', help='Printer identifier (e.g. usb://0x04f9:0x209b)')
    
    args = parser.parse_args()
    
    try:
        print_label(args.text, printer_identifier=args.printer, model=args.model, label_size=args.size, red=args.red, dry_run=args.dry_run)
    except Exception as e:
        print(f"Error: {e}")
