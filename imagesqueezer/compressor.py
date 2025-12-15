from PIL import Image
from pathlib import Path
import os

def process_image(image_path: Path, output_dir: Path, quality: int = 80) -> Path:
    """
    Resizes (optional) and converts an image to WebP.
    Returns the path to the saved WebP image.
    """
    img = Image.open(image_path)
    
    # Calculate new filename
    output_filename = image_path.stem + ".webp"
    output_path = output_dir / output_filename
    
    # Save as WebP
    img.save(output_path, "WEBP", quality=quality)
    
    return output_path
