"""Build small, labeled QA sheets from decoded local video frames."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
folder = root / 'output' / ((sys.argv[1] if len(sys.argv) > 1 else 'final') + '-qa')
frames = json.loads((folder / 'frames.json').read_text())
for start in range(0, len(frames), 6):
    group = frames[start:start + 6]
    sheet = Image.new('RGB', (1280, 1170), '#102d22')
    draw = ImageDraw.Draw(sheet)
    for i, frame in enumerate(group):
        x, y = (i % 2) * 640, (i // 2) * 390
        with Image.open(folder / frame['file']) as source:
            sheet.paste(source.resize((640, 360)), (x, y + 30))
        draw.text((x + 12, y + 8), f"{frame['file']} | frame {frame['frame']} | {frame['seconds']:.2f}s", fill='white')
    sheet.save(folder / f'contact-{start // 6 + 1}.jpg', quality=92)
print('Created five decoded-frame QA contact sheets.')
