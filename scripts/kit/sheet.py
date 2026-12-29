"""contact sheet: sheet.py DIR OUT.jpg COLS CELL_WIDTH [every_nth]"""
import sys,glob
from PIL import Image,ImageDraw
d,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fs=[f for f in sorted(glob.glob(d+'/*.jpg')) if 'tmp' not in f][::int(sys.argv[5]) if len(sys.argv)>5 else 1]; h=w*16//9; S=Image.new('RGB',(c*w,-(-len(fs)//c)*h))
for i,f in enumerate(fs):
    n=f.split('/')[-1][2:-4]; x=Image.open(f).convert('RGB').resize((w,h)); ImageDraw.Draw(x).text((4,4),n if '.' in n else '%.1f'%(int(n)/30),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); S.paste(x,(i%c*w,i//c*h))
S.save(o,quality=82); print(S.size,len(fs))
