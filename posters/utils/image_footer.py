# posters/utils/image_footer.py
from PIL import Image, ImageDraw, ImageFont
import os
import uuid

def generate_footer_image(base_image_path, name, address, contact, logo_filename=None,
                          media_root=None, processed_dir='processed', font_path=None):
    """
    Creates a temporary poster image with footer text and optional logo.
    Returns the relative path (MEDIA_ROOT / processed / filename).
    """
    # Paths and dirs
    if media_root is None:
        raise ValueError("media_root required")
    proc_dir = os.path.join(media_root, processed_dir)
    os.makedirs(proc_dir, exist_ok=True)

    # Load base image
    img = Image.open(base_image_path).convert("RGBA")
    draw = ImageDraw.Draw(img)

    # Optional logo
    if logo_filename:
        logo_path = os.path.join(media_root, 'logos', logo_filename)
        if os.path.exists(logo_path):
            try:
                logo = Image.open(logo_path).convert("RGBA")
                # scale logo to fit
                max_w = int(img.width * 0.18)
                aspect = logo.height / logo.width
                logo = logo.resize((max_w, int(max_w * aspect)), Image.LANCZOS)
                # paste top-right with some margin
                x = img.width - logo.width - 40
                y = 40
                img.paste(logo, (x, y), logo)
            except Exception:
                # ignore logo errors
                pass

    # Footer text composition
    footer_lines = []
    if name: footer_lines.append(name)
    if address: footer_lines.append(address)
    if contact: footer_lines.append(f"Contact: {contact}")
    footer_text = "\n".join(footer_lines).strip()

    # Choose font
    font_path = font_path or "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    # fallback if not exists
    if not os.path.exists(font_path):
        font_path = None

    font_size = max(18, int(img.width * 0.028))
    try:
        font = ImageFont.truetype(font_path, font_size) if font_path else ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    # Measure text
    lines = footer_text.split("\n")
    line_heights = [draw.textsize(line, font=font)[1] for line in lines]
    text_w = max(draw.textsize(line, font=font)[0] for line in lines) if lines else 0
    text_h = sum(line_heights) + (len(lines)-1) * 6

    # Position: bottom-left with padding
    padding_x = 40
    padding_y = 30
    x = padding_x
    y = img.height - text_h - padding_y

    # Semi-transparent rectangle background
    box_margin = 20
    box = [x - box_margin, y - box_margin,
           x + text_w + box_margin, y + text_h + box_margin]
    # create an overlay for alpha
    overlay = Image.new('RGBA', img.size, (255,255,255,0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rectangle(box, fill=(0,0,0,150))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    # Draw lines
    current_y = y
    for line in lines:
        draw.text((x, current_y), line, fill=(255,255,255,255), font=font)
        current_y += draw.textsize(line, font=font)[1] + 6

    # Save temp file
    filename = f"{uuid.uuid4().hex}.jpg"
    out_path = os.path.join(proc_dir, filename)
    # convert to RGB before saving as jpg
    img.convert("RGB").save(out_path, format="JPEG", quality=85)

    # return relative path from MEDIA_ROOT
    return os.path.join(processed_dir, filename)
