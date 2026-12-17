"""Create a timecoded contact sheet solely from decoded movie frames."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PICKS = [83,342,459,581,695,886,1132,1322,1432,1575,1742,1930,
         2182,2530,2748,3056,3224,3519,3673,3851,4056,4365,4497,4744,
         4996,5165,5362,5541,5704,5791,5944,6239,6477,6860,7056,7330,
         7516,7728,7957,8221,8517,8807,9036,9154]

def tc(frame):
    seconds, frames = divmod(frame - 1,48)
    minutes, seconds = divmod(seconds,60)
    return f'{minutes:02}:{seconds:02}:{frames:02}'

def sheet(frames, selected, output, count):
    root = Path('C:/Windows/Fonts')
    def face(file, size):
        try:
            return ImageFont.truetype(str(root / file),size)
        except OSError:
            return ImageFont.load_default(size=size)
    w,h,gap,margin,cap = 400,225,16,35,42
    n = len(selected)
    width = 2*margin + w*4 + 3*gap
    top = 110
    height = top + (h+cap)*((n+3)//4) + 17
    ink, gold, pearl, ash = '#0d1219','#e4bd85','#eee7d5','#93a5b6'
    page = Image.new('RGB',(width,height),ink)
    d = ImageDraw.Draw(page)
    main, cn, note = face('georgia.ttf',39),face('msyhl.ttc',30),face('segoeui.ttf',18)
    clock, ix = face('consola.ttf',17),face('consola.ttf',16)
    d.text((margin,65),'M I S T F A L L',font=main,fill=pearl,anchor='ls')
    d.line((342,34,342,67), fill='#79684f',width=1)
    d.text((370,63),'门 后 云 海',font=cn,fill=gold,anchor='ls')
    d.text((width-margin,60),f'3840 × 2160     /     48 FPS     /     {tc(count+1)}',font=note,fill=ash,anchor='rs')
    d.line((margin,89,width-margin-1,89),fill='#38444e')
    for j,frame in enumerate(selected):
        x,y = (j%4)*w,(j//4)*h
        xx,yy = margin + (j%4)*(w+gap),top+(j//4)*(h+cap)
        page.paste(frames.crop((x,y,x+w,y+h)),(xx,yy))
        d.text((xx,yy+h+21),tc(frame),font=clock,fill=gold,anchor='ls')
        d.text((xx+w,yy+h+21),f'F  {frame:04}',font=ix,fill=ash,anchor='rs')
    output.parent.mkdir(exist_ok=True, parents=True)
    page.save(output,quality=93,optimize=True,subsampling=0)
