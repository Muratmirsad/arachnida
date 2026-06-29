import os
import argparse
from PIL import Image, UnidentifiedImageError
from PIL.ExifTags import TAGS, GPSTAGS

def analyze_image(filepath, remove_metadata=False):
    """Görseli analiz eder, metadataları yazdırır ve istenirse kalıcı olarak siler."""
    if not os.path.exists(filepath):
        print(f"Warning: File not found at '{filepath}'.")
        return

    try:
        image = Image.open(filepath)
    except UnidentifiedImageError:
        print(f"Error: Cannot identify image file '{filepath}'.")
        return
    except IOError as e:
        print(f"Error: Could not read file '{filepath}'. - {e}")
        return

    print(f"\n--- Metadata Analysis: {os.path.basename(filepath)} ---")
    print(f"  Format: {image.format}")
    print(f"  Size: {image.size[0]}x{image.size[1]}")
    print(f"  Mode: {image.mode}")

    #* KONTROL
    info = image.info
    if info:
        print("  --- Basic Info ---")
        for key, value in info.items():
            if key not in ['exif', 'icc_profile']: # Çıktıyı boğmamak için uzun verileri filtrele
                display_value = str(value)[:100] + "..." if len(str(value)) > 100 else value
                print(f"    {key}: {display_value}")

    exif_data = image.getexif()

    if not exif_data:
        print("  No EXIF data found in this file.")
    else:
        print("  --- EXIF Data ---")
        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, tag_id)
            
            if isinstance(value, bytes):
                try:
                    value = value.decode('utf-8', errors='ignore').strip('\x00')
                except Exception:
                    pass
            print(f"    {tag_name}: {value}")

            #?    --- SUBIFD KISMI ---
            if tag_id == 0x8769:
                try:
                    sub_ifd = exif_data.get_ifd(tag_id)
                    print("\n    --> Detailed Camera Data (SubIFD):")
                    for sub_tag_id, sub_value in sub_ifd.items():
                        sub_tag_name = TAGS.get(sub_tag_id, sub_tag_id)
                        print(f"        {sub_tag_name}: {sub_value}")
                except Exception:
                    pass

            # 0x8825: Konum Verileri
            elif tag_id == 0x8825:
                try:
                    gps_ifd = exif_data.get_ifd(tag_id)
                    print("\n    --> Location Data (GPS):")
                    for gps_tag_id, gps_value in gps_ifd.items():
                        gps_tag_name = GPSTAGS.get(gps_tag_id, gps_tag_id)
                        print(f"        {gps_tag_name}: {gps_value}")
                except Exception:
                    pass

    # BONUSSS
    if remove_metadata:
        try:
            data = list(image.getdata())
            clean_image = Image.new(image.mode, image.size)
            clean_image.putdata(data)
            
            save_kwargs = {}
            if image.format in ['JPEG', 'JPG']:
                save_kwargs['quality'] = 'keep'
            
            clean_image.save(filepath, format=image.format, **save_kwargs)
            print(f"\n  [SUCCESS] All metadata totally wiped from '{os.path.basename(filepath)}'.")
        except Exception as e:
            print(f"  [ERROR] Failed to wipe metadata: {e}")

def main():
    parser = argparse.ArgumentParser(description="Scorpion: Parses and displays metadata for image files.")
    parser.add_argument("files", nargs='+', help="One or more image files to analyze.")
    parser.add_argument("-r", "--remove", action="store_true", help="Bonus option: Removes metadata from the images.")
    args = parser.parse_args()

    for path in args.files:
        if os.path.isfile(path):
            analyze_image(path, args.remove)
        elif os.path.isdir(path): #! PDF buga sebep oluyor, burasını kontrol et
            print(f"Warning: '{path}' is a directory. Scorpion only accepts files. Skipping...")
        else:
            print(f"Error: Path not found: '{path}'")

if __name__ == "__main__":
    main()