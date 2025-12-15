import blurhash
from PIL import Image
from pathlib import Path
import json

def generate_blurhash(image_path: Path) -> Path:
    """
    Generates a BlurHash for the given image and saves it to a sidecar JSON file.
    Returns the path to the saved JSON file.
    """
    img = Image.open(image_path)
    img.thumbnail((100, 100))  # Resize for faster calculation
    
    # Calculate BlurHash
    # components (4, 3) is a standard good default
    hash_str = blurhash.encode(img, x_components=4, y_components=3)
    
    data = {
        "blurhash": hash_str,
        "width": img.width,
        "height": img.height,
        "original_width": Image.open(image_path).width, # Get original dimensions
        "original_height": Image.open(image_path).height
    }
    
    output_path = image_path.with_suffix(".json")
    
    with open(output_path, "w") as f:
        json.dump(data, f, indent=4)
        
    return output_path
