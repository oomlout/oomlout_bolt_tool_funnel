"""Make review contact sheets from published renders and rendered PDF pages."""
from pathlib import Path
import math
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from funnel_config import load, part_id

def main():
    items=load(); output=ROOT/'docs'/'screenshots'; output.mkdir(parents=True,exist_ok=True)
    temporary=ROOT/'build'/'presentation'/'pdf_review'; temporary.mkdir(parents=True,exist_ok=True)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 16) if Path('C:/Windows/Fonts/arial.ttf').exists() else ImageFont.load_default(16)
    for mode in ('renders','drawings'):
        cols=4; cellw=380; cellh=270 if mode=='renders' else 535
        canvas=Image.new('RGB',(cols*cellw,math.ceil(len(items)/cols)*cellh),'#e9ebe8')
        draw=ImageDraw.Draw(canvas)
        for i,item in enumerate(items):
            folder=ROOT/'parts_funnels'/part_id(item)
            if mode=='renders': source=folder/'3dpr_presentation.png'
            else:
                prefix=temporary/part_id(item)
                subprocess.run(['pdftoppm','-f','1','-l','1','-scale-to','850','-png','-singlefile',str(folder/'dimensioned.pdf'),str(prefix)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
                source=prefix.with_suffix('.png')
            with Image.open(source) as image:
                image=image.convert('RGB'); image.thumbnail((cellw-16,cellh-35),Image.Resampling.LANCZOS)
                x=(i%cols)*cellw+(cellw-image.width)//2; y=(i//cols)*cellh+8
                canvas.paste(image,(x,y))
            title=part_id(item).replace('_',' ')
            if len(title)>45: title=title[:42]+'...'
            draw.text(((i%cols)*cellw+10,(i//cols)*cellh+cellh-23),title,font=font,fill='#263733')
        canvas.save(output/(mode+'_contact_sheet.png'),optimize=True)
    print(f'Created contact sheets for {len(items)} funnels.')
if __name__ == '__main__': main()
