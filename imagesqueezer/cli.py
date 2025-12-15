import typer
from rich.console import Console
from rich.progress import track
from rich.table import Table
from pathlib import Path
from typing import Optional
from .compressor import process_image
from .features import generate_blurhash
import os

app = typer.Typer()
console = Console()

@app.command()
def main(
    source: Path = typer.Argument(..., help="Path to image file or directory"),
    out: Path = typer.Option(None, "--out", "-o", help="Output directory"),
    quality: int = typer.Option(80, "--quality", "-q", help="WebP quality (0-100)"),
    blurhash_enabled: bool = typer.Option(False, "--blurhash", "-b", help="Generate BlurHash sidecar files"),
):
    """
    ImageSqueezer: Optimize images to WebP and optionally generate BlurHashes.
    """
    
    # 1. Gather files
    files_to_process = []
    if source.is_file():
        files_to_process.append(source)
    elif source.is_dir():
        # Recursive search for common image extensions
        extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}
        for root, _, files in os.walk(source):
            for file in files:
                if Path(file).suffix.lower() in extensions:
                    files_to_process.append(Path(root) / file)
    else:
        console.print(f"[bold red]Error:[/bold red] Source '{source}' not found.")
        raise typer.Exit(code=1)

    if not files_to_process:
        console.print("[yellow]No images found to process.[/yellow]")
        raise typer.Exit()

    # Determine output directory
    if out:
        out.mkdir(parents=True, exist_ok=True)
    else:
        # If no output dir specified, use 'optimized' folder next to source
        if source.is_file():
            out = source.parent / "optimized"
        else:
            out = source / "optimized"
        out.mkdir(parents=True, exist_ok=True)

    # 2. Process images with progress bar
    results = []
    
    for img_path in track(files_to_process, description="Squeezing images..."):
        try:
            # Compression
            # Maintain directory structure relative to source if source is a directory
            if source.is_dir():
                relative_path = img_path.relative_to(source)
                target_dir = out / relative_path.parent
                target_dir.mkdir(parents=True, exist_ok=True)
            else:
                target_dir = out

            optimized_path = process_image(img_path, target_dir, quality=quality)
            
            # Feature: Blurhash
            if blurhash_enabled:
                generate_blurhash(optimized_path) # Generate from optimized to save standard size or original? User said "features.py: Create a function generate_blurhash(image_path) ... if input is img.jpg, output img.json". 
                # Let's run it on the *original* or *optimized*? 
                # Typically blurhash is calculated on the image you serve. 
                # The user requirement said: "if input is img.jpg, output img.json". 
                # Be careful: process_image returns a .webp path.
                # If we want the json alongside the webp, we should pass the optimized path to generate_blurhash 
                # OR pass the original path but save it to the output dir. 
                # My generate_blurhash implementation saves sidecar to the input path's loc.
                # So if I pass optimized_path, it will save .json next to the .webp. This is likely desired.
            
            # Stats
            original_size = img_path.stat().st_size
            optimized_size = optimized_path.stat().st_size
            results.append({
                "name": img_path.name,
                "original": original_size,
                "optimized": optimized_size
            })
            
        except Exception as e:
            console.print(f"[red]Failed to process {img_path.name}: {e}[/red]")

    # 3. Summary Table
    table = Table(title="Optimization Summary")
    table.add_column("Image", style="cyan")
    table.add_column("Original Size", justify="right")
    table.add_column("Optimized Size", justify="right")
    table.add_column("Saved", justify="right", style="green")

    total_orig = 0
    total_opt = 0

    for res in results:
        saved_bytes = res["original"] - res["optimized"]
        saved_pct = (saved_bytes / res["original"]) * 100 if res["original"] > 0 else 0
        
        table.add_row(
            res["name"],
            f"{res['original']/1024:.1f} KB",
            f"{res['optimized']/1024:.1f} KB",
            f"{saved_pct:.1f}%"
        )
        total_orig += res["original"]
        total_opt += res["optimized"]

    console.print(table)
    
    if total_orig > 0:
        total_saved_pct = ((total_orig - total_opt) / total_orig) * 100
        console.print(f"[bold]Total Space Saved:[/bold] {total_saved_pct:.1f}%")

if __name__ == "__main__":
    app()
