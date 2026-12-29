"""captions.txt -> captions.ass.  Lines:  start end words   (end = start of the last word). Colour marks before a word: *yellow ~blue !red +green
labels.json (optional): [{"t0":13,"t1":17,"text":"TOO LOW!","color":"!","y":330},
 {"t0":13,"t1":17,"count":[6,50],"until":16.4,"unit":" m","color":"~","log":false}, {"t0":117,"t1":121,"text":"EUROPE","follow":"name","color":"~"}]  follow uses points.json"""
import json,os
H={'w':'&HFFFFFF&','*':'&H2FD6FF&','~':'&HFFE34A&','!':'&H5A4BFF&','+':'&H7DF06A&'}; E=[]
ts=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60)
def ev(a,b,st,tx,l=1): E.append(f'Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}')
G=[l.split(None,2) for l in open('captions.txt',encoding='utf8') if l.strip()]; G=[(float(a),float(b),c.strip()) for a,b,c in G]
for k,(a,l,tx) in enumerate(G):
    a=max(0,a-.05); w=tx.split(); nx=G[k+1][0]-.05 if k+1<len(G) else 1e9; last=l+.28+.05*len(w[-1]); b=nx if nx-last<.45 else last
    plain=''.join(q.lstrip('*~!+')+' ' for q in w); fs=72 if len(plain)<=23 else int(72*23/len(plain))
    ev(a,b,'Cap','{\\fs%d\\fscx84\\fscy84\\t(0,90,\\fscx100\\fscy100)}'%fs+' '.join('{\\c%s}%s{\\c%s}'%(H[q[0]],q[1:],H['w']) if q[0] in '*~!+' and len(q)>1 else q for q in w),4)
P=json.load(open('points.json')) if os.path.exists('points.json') else {}; sm=lambda x:(lambda q:q*q*(3-2*q))(max(0,min(1,x)))
for d in json.load(open('labels.json')) if os.path.exists('labels.json') else []:
    a,b,c,y=d['t0'],d['t1'],H[d.get('color','w')],d.get('y',330)
    if 'count' in d:
        u,v=d['count']; t=a
        while t<b-1e-6:
            k=sm((t-a)/max(.1,d.get('until',b)-a)); q=u*(v/u)**k if d.get('log') else u+(v-u)*k; q=round(q,-2) if abs(q)>=1000 and abs(v)>=1000 and k<1 else round(q); ev(t,min(b,t+.1),'Hud','{\\an5\\pos(540,%d)\\c%s}%s%s'%(y,c,format(int(q),','),d.get('unit','')),3); t=round(t+.1,3)
    elif 'follow' in d:
        for f in range(int(a*30),int(b*30),2):
            q=P.get(str(f),{}).get(d['follow'])
            if q: k=100*sm((f/30-a)/.2); ev(f/30,(f+2)/30,'Hud','{\\an2\\pos(%.1f,%.1f)\\fs64\\fscx%d\\fscy%d\\c%s}%s'%(max(190,min(890,q[0])),q[1]-14,k,k,c,d['text']),3)
    else: ev(a,b,'Hud','{\\an5\\pos(540,%d)\\fs%d\\fad(80,120)\\c%s\\fscx60\\fscy60\\t(0,140,\\fscx100\\fscy100)}%s'%(y,min(120,int(1500/max(1,len(d['text'])))),c,d['text']),3)
F='Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
st=lambda n,s,o,al,mv:f'Style: {n},Poppins ExtraBold,{s},&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,0,0,1,{o},3,{al},40,40,{mv},1\n'
open('captions.ass','w',encoding='utf8').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n[V4+ Styles]\n'+F+st('Cap',72,7,2,560)+st('Hud',120,9,5,0)+'[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'+'\n'.join(E)+'\n'); print('captions',len(G),'events',len(E))
