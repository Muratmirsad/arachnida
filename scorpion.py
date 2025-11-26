import os
import argparse
from PIL import Image, UnidentifiedImageError
from PIL.ExifTags import TAGS

def analyze_image(filepath):
    """Analyzes a single image file and prints its metadata."""
    if not os.path.exists(filepath):
        # This check is now handled in main, but kept for safety if called directly.
        print(f"Warning: File not found at '{filepath}'.")
        return

    try:
        image = Image.open(filepath)
    except UnidentifiedImageError:
        print(f"Error: Cannot identify image file '{filepath}'. It may be corrupted or not a supported format.")
        return
    except IOError as e:
        print(f"Error: Could not read file '{filepath}'. - {e}")
        return

    print(f"\n--- Metadata Analysis: {os.path.basename(filepath)} ---")
    
    print(f"  Format: {image.format}")
    print(f"  Size: {image.size[0]}x{image.size[1]}")
    print(f"  Mode: {image.mode}")

    exif_data = image.getexif()

    if not exif_data:
        print(" No EXIF data found in this file.")
    else:
        print("  --- EXIF Data ---")
        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, tag_id)
            
            if isinstance(value, bytes):
                try:
                    value = value.decode('utf-8', errors='ignore').strip('\x00')
                except Exception:
                    pass # If decoding fails, leave it as bytes

            print(f"    {tag_name}: {value}")


def main():
    """Main function, gets file/dir paths and runs the analyzer."""
    parser = argparse.ArgumentParser(description="Parses and displays metadata for image files. Can also scan directories.")
    parser.add_argument("paths", nargs='+', help="One or more image files or directories to analyze.")
    parser.add_argument("-d", "--directory", action="store_true", help="Enable directory scanning. If specified, paths that are directories will be scanned for images.")
    args = parser.parse_args()

    image_extensions = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff')

    for path in args.paths:
        if os.path.isdir(path):
            if args.directory:
                print(f"\n>>> Scanning directory: {path}")
                # Recursively walk through the directory
                for root, _, files in os.walk(path):
                    for filename in files:
                        if filename.lower().endswith(image_extensions):
                            filepath = os.path.join(root, filename)
                            analyze_image(filepath)
            else:
                print(f"Info: '{path}' is a directory. Skipping. Use the -d flag to scan directories.")
        elif os.path.isfile(path):
            analyze_image(path)
        else:
            print(f"Error: Path not found or is not a valid file/directory: '{path}'")

if __name__ == "__main__":
    main()