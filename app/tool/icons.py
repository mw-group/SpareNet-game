# Makes every app icon from tool/icon.png (1024 x 1024, no transparency): the iOS icon set and the Android
# launcher icons. Run it from the app folder after changing the picture: python3 tool/icons.py
# Needs Pillow. The files it writes are kept in git, so building the app does not need this script.
import glob, os
from PIL import Image

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
source = Image.open(os.path.join(here, 'tool', 'icon.png')).convert('RGB')
count = 0
for pattern in ('ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-*.png', 'android/app/src/main/res/mipmap-*/ic_launcher.png'):
    for path in glob.glob(os.path.join(here, pattern)):
        size = Image.open(path).size
        # Written through an open file: the folder may not allow replacing a file by a new one.
        with open(path, 'wb') as out:
            source.resize(size, Image.LANCZOS).save(out, 'PNG')
        count += 1
print(count, 'icons written')
