import sys
from PIL import Image, ImageDraw, ImageFont
from brother_ql.conversion import convert
from brother_ql.backends.helpers import send
from brother_ql.raster import BrotherQLRaster

# --- KONFIGURATION ---
MODEL = 'QL-800'
LABEL_NAME = '62'  # 62mm Endlos-Etikett
# Die USB-ID für den QL-800 ist standardmäßig 0x04f9:0x209b
PRINTER_IDENTIFIER = 'usb://0x04f9:0x209b' 

def create_label_image():
    """
    Erstellt das Bild:
    "Hello" (Schwarz auf Rot)
    "World" (Rot auf Weiß)
    """
    # 62mm Breite entspricht ca 696 Pixeln Druckbreite
    width = 696
    height = 300 
    
    # WICHTIG: Mode 'RGB' nutzen für Rot/Schwarz Druck
    img = Image.new('RGB', (width, height), color='white')
    d = ImageDraw.Draw(img)
    
    # Schriftart laden (Fallback auf Standard, falls Arial fehlt)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 80)
    except OSError:
        font = ImageFont.load_default()
    
    text1 = "Hello"
    text2 = "World"
    
    # Textgrößen berechnen (Kompatibel mit alten und neuen Pillow Versionen)
    try:
        l1, t1, r1, b1 = d.textbbox((0, 0), text1, font=font)
        w1, h1 = r1 - l1, b1 - t1
        l2, t2, r2, b2 = d.textbbox((0, 0), text2, font=font)
        w2, h2 = r2 - l2, b2 - t2
    except AttributeError:
        w1, h1 = d.textsize(text1, font=font)
        w2, h2 = d.textsize(text2, font=font)

    # Positionierung
    start_x = 50
    y = (height - h1) / 2
    
    # 1. "Hello" - Roter Hintergrund, Schwarzer Text
    padding = 10
    d.rectangle([start_x - padding, y - padding, start_x + w1 + padding, y + h1 + padding], fill=(255, 0, 0))
    d.text((start_x, y), text1, fill='black', font=font)
    
    # 2. "World" - Weißer Hintergrund, Roter Text
    world_x = start_x + w1 + (padding * 4)
    d.text((world_x, y), text2, fill=(255, 0, 0), font=font)
    
    return img

def print_label(save_path=None):
    print("Generiere Bild...")
    im = create_label_image()

    if save_path:
        print(f"Speichere Bild als {save_path}...")
        im.save(save_path)
        print("Fertig gespeichert. Kein Druckauftrag gesendet.")
        return

    print("Konvertiere für Brother QL-800...")
    qlr = BrotherQLRaster(MODEL)
    qlr.exception_on_warning = True

    instructions = convert(
        qlr=qlr, 
        images=[im], 
        label=LABEL_NAME, 
        cut=True, 
        dither=True, 
        compress=False, 
        red=True  # WICHTIG: Das aktiviert den Schwarz/Rot-Modus
    )

    print(f"Sende an Drucker ({PRINTER_IDENTIFIER})...")
    try:
        # Hier wird direkt an USB gesendet (Linux-Weg), nicht an Windows-Treiber
        send(instructions, PRINTER_IDENTIFIER)
        print("Erfolgreich gesendet!")
    except Exception as e:
        print(f"Fehler beim Senden: {e}")
        print("Tipp: Hast du Schreibrechte auf USB? (Versuche sudo)")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--debug":
         print_label(save_path="debug_label.png")
    else:
         print_label()