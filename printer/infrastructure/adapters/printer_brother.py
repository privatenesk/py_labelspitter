from typing import List
from PIL import Image, ImageDraw, ImageFont
from brother_ql.conversion import convert
from brother_ql.backends.helpers import send
from brother_ql.raster import BrotherQLRaster
from ...domain.ports import PrinterPort

class BrotherPrinterAdapter(PrinterPort):
    def __init__(self, printer_identifier: str, model: str = 'QL-800', label_name: str = '62', red: bool = True):
        self.printer_identifier = printer_identifier
        self.model = model
        self.label_name = label_name
        self.red = red

    def print(self, lines: List[str], job_id: str = None) -> str:
        print(f"Starting print job for: {lines} on printer {self.printer_identifier}")
        
        # 1. Generate Image (Same logic as FilePrinterAdapter - ideally this should be a shared helper)
        print("Generating label image...")
        width = 696
        height = 300
        img = Image.new('RGB', (width, height), color='white')
        d = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        except OSError:
            print("Font not found, utilizing default font.")
            font = ImageFont.load_default()
            
        y_offset = 50
        for line in lines:
            try:
                l, t, r, b = d.textbbox((0, 0), line, font=font)
                w, h = r - l, b - t
            except AttributeError:
                w, h = d.textsize(line, font=font)
            
            x = (width - w) / 2
            d.text((x, y_offset), line, fill='black', font=font)
            y_offset += h + 10

        # 2. Convert to Brother Instructions
        print("Converting image to Brother raster instructions...")
        qlr = BrotherQLRaster(self.model)
        qlr.exception_on_warning = True
        
        instructions = convert(
            qlr=qlr, 
            images=[img], 
            label=self.label_name, 
            cut=True, 
            dither=True, 
            compress=False, 
            red=self.red 
        )

        # 3. Send to Printer
        print(f"Sending instructions to printer port: {self.printer_identifier}")
        send(instructions, self.printer_identifier)
        
        print("Print job completed successfully.")
        return "Printed Successfully"
