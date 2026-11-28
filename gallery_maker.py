import os

from PIL import Image
from PIL.ExifTags import TAGS

def is_img(filename: str):
    try:
        with Image.open(filename) as img:
            img.verify()
            return True
    except (IOError, SyntaxError):
        return False

def get_date(exifdata):
    for tagid in exifdata:
        tagname = TAGS.get(tagid, tagid)

        if "DateTime" in tagname:
            value: str = exifdata.get(tagid)
            date = value.split()[0]
            year, month, day = date.split(":")
            return f"{month}_{day}_{year}"
    return "NO_DATE"

def get_camera(exifdata):
    make: str = None
    model: str = None
    for tagid in exifdata:
        tagname = TAGS.get(tagid, tagid)

        if make != None and model != None:
            break

        if "Make" in tagname:
            make = exifdata.get(tagid).strip()
            continue

        if "Model" in tagname:
            model = exifdata.get(tagid).strip()

    camera = f"{make} {model}"

    if make == None:
        if model == None:
            camera = "UNKNOWN_CAMERA"
        else:
            camera = model
    else:
        for word in make.split():
            if word.lower() in model.lower():
                camera = model
                break

    return camera.upper().replace(" ", "_")

path = input("Directory name: ")
print(f'Reading directory "{path}"...')

filenames = os.listdir(path)
filenames = [f for f in filenames if os.path.isfile(path + '/' + f)]
print(f"Found {len(filenames)} files.")

images = []
for fname in filenames:
    fp = f"{path}/{fname}"
    if not is_img(fp):
        continue

    img = Image.open(fp)
    exifdata = img.getexif()
    date = get_date(exifdata)
    camera = get_camera(exifdata)

    if date == "NO_DATE":
        if input(f'Date missing for "{fname}". Would you like to manually add a date? (y/n) ').lower() in ["y", "yes"]:
            date = input(f"Input date for {fname}: ")

    if camera == "UNKNOWN_CAMERA":
        if input(f'Camera information for "{fname}" is missing. Would you like to manually add a camera? (y/n) ').lower() in ["y", "yes"]:
            camera = input(f"Input camera information for {fname}: ")

    name = f"_{fname.split(".")[0]}"
    desc = f"<p>> {camera}<br>> {date}</p>"
    images.append([
        fname,
        name,
        desc
    ])

images.sort(key = lambda x: x[0])

img_map = []
for i, img_data in enumerate(images):
    img_map.append(f"[{i}, {img_data}]")

output = "gallery_output.txt"
print(f"Created new image gallery for directory {path}. Writing to {output}...")
try:
    with open(output, 'w', encoding="utf-8") as file:
        file.write(",\n".join(img_map))

    print(f"Successfully wrote to {output}.")

except Exception as e:
    print(f"Error writing gallery output to file: {e}")