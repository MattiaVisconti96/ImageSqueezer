# ImageSqueezer

> **A production-ready CLI & GUI tool for high-performance image optimization.**

ImageSqueezer is a powerful Python tool designed to streamline your image optimization workflow. It automatically converts images to efficient **WebP** format and generates **BlurHash** strings for elegant frontend placeholders. It offers both a robust **Command Line Interface (CLI)** for automation and a beautiful **Modern GUI** for ease of use.

## 🚀 Key Features

*   **Smart Compression**: Automatically resizes and converts images to WebP, significantly reducing file size while maintaining visual quality.
*   **BlurHash Integration**: Optionally generates BlurHash strings for every image, enabling smooth progressive loading experiences.
*   **Modern GUI**: A professional, dark-themed graphical interface built with `customtkinter`.
*   **Batch Processing**: Squeeze a single file or recursively process entire directories.
*   **Rich Reporting**: CLI features rich progress bars and summary tables; GUI offers real-time status updates.
*   **Developer Friendly**: Open source and built with modern Python type hinting.

## 🛠️ Installation

Requirements: **Python 3.10+**

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/ImageSqueezer.git
    cd ImageSqueezer
    ```

2.  Install dependencies (including GUI requirements):
    ```bash
    pip install -r requirements.txt
    # OR manually
    pip install typer[all] rich Pillow blurhash-python customtkinter packaging
    ```
    *Note: If using Poetry, run `poetry install`.*

## 🖥️ GUI Usage

Launch the modern graphical interface:

```bash
python gui.py
```

**Features:**
*   **Drag & Drop optimized**: Simple folder selection.
*   **Dark Mode**: Elegant "Dark Blue" theme by default.
*   **Non-Blocking**: Processing runs in the background, keeping the UI responsive.
*   **Visual Feedback**: Progress bars and status indicators.

## � CLI Usage

The basic command structure is `squezzer [SOURCE] [OPTIONS]`.

### Optimize a single image
```bash
python -m imagesqueezer.cli path/to/image.jpg
```

### Optimize a directory
Recursively finds all images in the folder and saves them to an `optimized/` folder by default.
```bash
python -m imagesqueezer.cli ./assets
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `--out`, `-o` | Specify a custom output directory. | `optimized/` relative to source |
| `--quality`, `-q` | Set WebP quality factor (0-100). | `80` |
| `--blurhash`, `-b` | Enable generation of sidecar `.json` files containing BlurHash data. | `False` |
| `--help` | Show the help message and exit. | |

### Example with all options
Optimize all images in `input_images/`, save them to `dist/images/`, use quality `90`, and generate BlurHashes:

```bash
python -m imagesqueezer.cli input_images/ --out dist/images/ --quality 90 --blurhash
```

## 📂 Output Structure

When using the `--blurhash` feature, ImageSqueezer creates a sidecar JSON file for each image:

**Input:**
```
assets/
└── photo.jpg
```

**Output:**
```
optimized/
├── photo.webp       # Optimized image
└── photo.json       # Metadata & BlurHash
```

**Content of `photo.json`:**
```json
{
    "blurhash": "LEHV6nWB2yk8pyo0adR*.7kCMdnj",
    "width": 800,
    "height": 600,
    "original_width": 1920,
    "original_height": 1080
}
```

## 🤝 Contributing

Contributions are welcome!

1.  Clone the repository.
2.  Install dependencies.
3.  Run the CLI or GUI to test your changes.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
