"""Pack the Blender frames into the site's WebP atlases with Python and Pillow."""
from pathlib import Path
import sys

from PIL import Image, ImageEnhance

source = Path(sys.argv[1])
assets = Path(__file__).resolve().parents[1] / 'assets'
assets.mkdir(exist_ok=True)


def load(name):
    return Image.open(source / (name + '.png')).convert('RGBA')


def export(im, name):
    im.save(assets / (name + '.webp'), quality=89, method=5)


for name in ('beacon','village','sail','cloud-0','cloud-1','bush-0','bush-1'):
    im = load(name)
    if name.startswith('cloud'):
        r,g,b,a = im.split()
        im = Image.merge('RGBA', (r, g.point(lambda v: v*.77+60), b.point(lambda v: v*.47+135), a))
    export(im,name)

for index, name in enumerate(('niulai','feidudu','naiwa')):
    face = load(f'face-{index}')
    export(face.resize((160,160),Image.Resampling.LANCZOS),name)
    for page in range(2):
        sheet = Image.new('RGBA',(576*4,832*4))
        for tile in range(16):
            frame = load(f'{index}-{16*page+tile:02d}')
            frame = ImageEnhance.Color(frame).enhance(1.07)
            sheet.paste(frame,(tile%4*576,tile//4*832))
        export(sheet,f'{name}-{page}')
