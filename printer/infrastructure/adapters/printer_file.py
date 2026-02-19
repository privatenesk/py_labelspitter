import os
from typing import List
from PIL import Image, ImageDraw, ImageFont
from ...domain.ports import PrinterPort

class FilePrinterAdapter(PrinterPort):
    def __init__(self, output_dir: str = "media"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def print(self, lines: List[str], job_id: str = None) -> str:
        # Create Image (Logic similar to original script but adapted for dynamic lines)
        width = 696
        height = 300
        img = Image.new('RGB', (width, height), color='white')
        d = ImageDraw.Draw(img)
        
        # Load Font
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        except OSError:
            font = ImageFont.load_default()
            
        # Draw Text
        y_offset = 50
        for line in lines:
            # Simple centering logic
            try:
                l, t, r, b = d.textbbox((0, 0), line, font=font)
                w, h = r - l, b - t
            except AttributeError:
                w, h = d.textsize(line, font=font)
            
            x = (width - w) / 2
            d.text((x, y_offset), line, fill='black', font=font)
            y_offset += h + 10

        # Save
        if job_id:
            filename = f"label_{job_id}.png"
        else:
            filename = f"label_{len(os.listdir(self.output_dir)) + 1}.png"
            
        path = os.path.join(self.output_dir, filename)
        img.save(path)
        return path
