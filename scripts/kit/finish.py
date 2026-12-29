"""finish.py FRAMES_DIR VOICE OUT.mp4 : captions + sound + encode in one go.
sfx.json: [[sound,time,gain,start,length,speed],...] (sounds made by sfx.py, or any file sfx/<name>.wav|mp3). music.mp3 is optional. [sound,"loop",gain,from,to] = ambience"""
import sys,json,subprocess,wave,os,glob,numpy as np
K=os.path.dirname(os.path.abspath(__file__)); fr,voice,out=sys.argv[1:4]; SR=44100; C={}; run=lambda c:subprocess.run(c,check=True)
def load(n):
    if n not in C:
        f=n if os.path.exists(n) else (glob.glob(f'sfx/{n}.wav')+glob.glob(f'sfx/{n}.mp3')+[None])[0]
        if not f: sys.exit('no such sound: '+n)
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); C[n]=a/max(1e-6,abs(a).max())
    return C[n]
N=len([f for f in os.listdir(fr) if f.endswith('.jpg')]); D=int(N/30*SR); M=np.zeros(D,np.float32)
if not os.path.isdir('sfx'): run([sys.executable,K+'/sfx.py','sfx'])
def put(a,t,g,fi,fo):
    a=np.array(a,np.float32); k=min(len(a),int(fi*SR)); a[:k]*=np.linspace(0,1,k); k=min(len(a),int(fo*SR)); a[len(a)-k:]*=np.linspace(1,0,k); i=int(max(0,t)*SR); n=min(len(a),D-i)
    if n>0: M[i:i+n]+=g*a[:n]
for q in json.load(open('sfx.json')) if os.path.exists('sfx.json') else []:
    if q[1]=='loop': a,b=(list(q[3:])+[0,N/30][len(q)-3:])[:2]; x=load(q[0]); put(np.tile(x,int((b-a)*SR/len(x))+1)[:int((b-a)*SR)],a,q[2],.6,1.); continue
    n,t,g,s,L,p=(list(q)+[None,None,.5,0,None,1][len(q):])[:6]; a=load(n)[int(s*SR):][:int((L or 999)*p*SR)]; put(np.interp(np.arange(0,max(1,len(a)-1),p),np.arange(len(a)),a) if p!=1 else a,t,g,.003,.1)
w=wave.open('fx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.tanh(M)*32000).astype('<i2').tobytes()); w.close()
mu=os.path.exists('music.mp3'); A='aresample=48000,aformat=channel_layouts=mono'; fc=f"[0:a]{A},loudnorm=I=-15:TP=-2:LRA=8,aresample=48000,apad,asplit[v][k];[1:a]{A},volume=0.6[f];"+(f"[2:a]{A},volume=0.16[m];[f][m]amix=inputs=2:duration=first:normalize=0[s];" if mu else "[f]anull[s];")+"[s][k]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=250[d];[v][d]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.84:level=false,pan=stereo|c0=c0|c1=c0[a]"
run(['ffmpeg','-y','-v','error','-i',voice,'-i','fx.wav']+(['-stream_loop','-1','-i','music.mp3'] if mu else [])+['-filter_complex',fc,'-map','[a]','-t',str(N/30),'mix.wav'])
if os.path.exists('captions.txt'): run([sys.executable,K+'/captions.py'])
vf='scale=out_range=tv:out_color_matrix=bt709'+(f',ass=captions.ass:fontsdir={K}' if os.path.exists('captions.ass') else '')+',format=yuv420p'
run(['ffmpeg','-y','-v','error','-framerate','30','-i',fr+'/f_%05d.jpg','-i','mix.wav','-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','19','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-movflags','+faststart',out+'.part.mp4']); os.replace(out+'.part.mp4',out); print('wrote',out,'%.2f s %.0f MB'%(N/30,os.path.getsize(out)/1e6))
