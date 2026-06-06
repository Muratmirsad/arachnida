import os
import argparse
from PIL import Image, UnidentifiedImageError
from PIL.ExifTags import TAGS, GPSTAGS

def analyze_image(filepath, remove_metadata=False):
    """Analyzes a single image file, prints its metadata, and optionally removes it."""
    if not os.path.exists(filepath):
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
        print("  No EXIF data found in this file.")
    else:
        print("  --- EXIF Data (Ana Dizin) ---")
        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, tag_id)
            
            if isinstance(value, bytes):
                try:
                    value = value.decode('utf-8', errors='ignore').strip('\x00')
                except Exception:
                    pass

            print(f"    {tag_name}: {value}")

            # --- EKSTRA ÖZELLİK: Alt Dizinlere (SubIFD) Sızma ---
            # 0x8769: Detaylı Kamera Ayarları (ExifOffset)
            if tag_id == 0x8769:
                try:
                    sub_ifd = exif_data.get_ifd(tag_id)
                    print("\n    --> --- Detaylı Kamera Verileri (SubIFD) ---")
                    for sub_tag_id, sub_value in sub_ifd.items():
                        sub_tag_name = TAGS.get(sub_tag_id, sub_tag_id)
                        print(f"        {sub_tag_name}: {sub_value}")
                except Exception as e:
                    print(f"        [Uyarı] SubIFD verileri okunurken hata: {e}")

            # 0x8825: Konum Verileri (GPSInfo)
            elif tag_id == 0x8825:
                try:
                    gps_ifd = exif_data.get_ifd(tag_id)
                    print("\n    --> --- Konum / Coğrafi Veriler (GPS) ---")
                    for gps_tag_id, gps_value in gps_ifd.items():
                        gps_tag_name = GPSTAGS.get(gps_tag_id, gps_tag_id)
                        print(f"        {gps_tag_name}: {gps_value}")
                except Exception as e:
                    print(f"        [Uyarı] GPS verileri okunurken hata: {e}")

    # --- Metadataları Silme İşlemi ---
    if remove_metadata:
        try:
            save_kwargs = {}
            if image.format in ['JPEG', 'JPG']:
                save_kwargs['quality'] = 'keep'
            
            image.save(filepath, exif=b"", **save_kwargs)
            print(f"\n  [BAŞARILI] Tüm metadatalar (Alt dizinler dahil) '{os.path.basename(filepath)}' dosyasından silindi.")
        except Exception as e:
            print(f"  [HATA] Metadatalar silinirken bir sorun oluştu: {e}")


def main():
    """Main function, gets file/dir paths and runs the analyzer."""
    parser = argparse.ArgumentParser(description="Parses and displays metadata for image files. Can also scan directories and remove metadata.")
    parser.add_argument("paths", nargs='+', help="One or more image files or directories to analyze.")
    parser.add_argument("-d", "--directory", action="store_true", help="Enable directory scanning. If specified, paths that are directories will be scanned for images.")
    parser.add_argument("-r", "--remove", action="store_true", help="Remove (strip) metadata from the processed images and overwrite them.")
    args = parser.parse_args()

    image_extensions = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff')

    for path in args.paths:
        if os.path.isdir(path):
            if args.directory:
                print(f"\n>>> Scanning directory: {path}")
                for root, _, files in os.walk(path):
                    for filename in files:
                        if filename.lower().endswith(image_extensions):
                            filepath = os.path.join(root, filename)
                            analyze_image(filepath, args.remove)
            else:
                print(f"Info: '{path}' is a directory. Skipping. Use the -d flag to scan directories.")
        elif os.path.isfile(path):
            analyze_image(path, args.remove)
        else:
            print(f"Error: Path not found or is not a valid file/directory: '{path}'")

if __name__ == "__main__":
    main()