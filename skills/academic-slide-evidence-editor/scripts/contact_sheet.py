"""Create numbered review sheets from the current render-log PNG list only."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

def sheet(logfile, out):
    logfile, out = Path(logfile), Path(out)
    data=json.loads(logfile.read_text(encoding='utf-8'))
    paths=[Path(p) for p in data.get('pngs',[])]
    if not paths: raise ValueError('No current PNGs recorded by renderer')
    out.mkdir(parents=True,exist_ok=True); results=[]
    for offset in range(0,len(paths),9):
        canvas=Image.new('RGB',(1200,780),'#e5e7eb'); draw=ImageDraw.Draw(canvas)
        for n,path in enumerate(paths[offset:offset+9]):
            if not path.is_absolute(): path=logfile.parent/path
            with Image.open(path) as image:
                thumb=ImageOps.contain(image.convert('RGB'),(384,224))
                x=(n%3)*400+8; y=(n//3)*260+26
                canvas.paste(thumb,(x,y)); draw.text((x,y-20),f'Slide {offset+n+1}',fill='black')
        dest=out/f'sheet-{offset//9+1}.png'; canvas.save(dest); results.append(str(dest))
    return results

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('render_log');p.add_argument('--out',required=True)
    a=p.parse_args();print(json.dumps(sheet(a.render_log,a.out)))
