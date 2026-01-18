from PIL import Image
import os
import shutil  # for copying non-webp files

input_dir = "test_data"
output_dir = "test_data_converted"
os.makedirs(output_dir, exist_ok=True)

for filename in os.listdir(input_dir):
    full_path = os.path.join(input_dir, filename)

    # Skip directories
    if not os.path.isfile(full_path):
        continue

    if filename.lower().endswith(".webp"):
        # Convert WebP → PNG
        img = Image.open(full_path)
        png_filename = os.path.splitext(filename)[0] + ".png"
        png_path = os.path.join(output_dir, png_filename)
        img.save(png_path, "PNG")
        print(f"Converted {filename} → {png_filename}")
    else:
        # Copy other files as-is
        shutil.copy(full_path, os.path.join(output_dir, filename))
        print(f"Copied {filename} → {filename}")
