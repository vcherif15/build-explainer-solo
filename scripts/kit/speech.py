"""Free narrator and word timing, both running in this workspace (setup.sh --voice first).
  speech.py say script.txt voice.mp3 [voice] [speed]     voices: speech.py voices
  speech.py samples "One sentence." am_michael,af_bella     one short mp3 per voice, to choose from
  speech.py words voice.mp3 script.txt                   words.txt: word@seconds, spelled like the script"""
import sys,os,re,glob,subprocess,difflib,numpy as np,soundfile as sf,sherpa_onnx as so
M=os.environ.get('MODELS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'models')); a=sys.argv
V=['af_alloy','af_aoede','af_bella','af_heart','af_jessica','af_kore','af_nicole','af_nova','af_river','af_sarah','af_sky','am_adam','am_echo','am_eric','am_fenrir','am_liam','am_michael','am_onyx','am_puck','am_santa','bf_alice','bf_emma','bf_isabella','bf_lily','bm_daniel','bm_fable','bm_george','bm_lewis']   # a=American b=British, f=female m=male
class tts:                                                               # Kokoro 82M: Apache-licensed, spells out unknown words instead of skipping them
    def __init__(s):
        from kokoro_onnx import Kokoro
        s.k=Kokoro(M+'/kokoro-v1/kokoro-v1.0.onnx',M+'/kokoro-v1/voices-v1.0.bin')
    def say(s,text,v,speed): return s.k.create(text,voice=v,speed=speed,lang='en-gb' if v[0]=='b' else 'en-us')
def mp3(x,sr,o): sf.write(o+'.wav',x,sr); subprocess.run(['ffmpeg','-y','-v','error','-i',o+'.wav','-af','loudnorm=I=-16:TP=-1.5','-ar','44100','-b:a','192k',o],check=True); os.remove(o+'.wav')
if a[1]=='voices': print(' '.join(V))
elif a[1]=='samples':
    T=tts()
    for v in a[3].split(','): mp3(*T.say(a[2],v,1.0),f'voice-{v}.mp3'); print('voice-%s.mp3'%v)
elif a[1]=='say':
    v=a[4] if len(a)>4 else 'am_michael'; T=tts(); sp=float(a[5]) if len(a)>5 else 1.0; x=[]; sr=24000
    for s in re.split(r'(?<=[.!?…])\s+',open(a[2],encoding='utf8').read().strip()):      # sentence by sentence: steady tone, natural gaps
        q,sr=T.say(s,v,sp); k=np.where(np.abs(q)>.01)[0]; q=q[max(0,k[0]-400):k[-1]+1200]; x+=[q,np.zeros(int(sr*(.30 if s[-1] in '?…' else .20)),np.float32)]
    x=np.concatenate(x); mp3(x,sr,a[3]); n=len(open(a[2],encoding='utf8').read().split()); print('%.1f s, %d words, %.2f words/s'%(len(x)/sr,n,n/(len(x)/sr)))
elif a[1]=='words':
    subprocess.run(['ffmpeg','-y','-v','error','-i',a[2],'-ac','1','-ar','16000','/tmp/w16.wav'],check=True); x,sr=sf.read('/tmp/w16.wav',dtype='float32'); d=glob.glob(M+'/*parakeet*')[0]+'/'
    r=so.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',model_type='nemo_transducer',num_threads=os.cpu_count() or 2)
    W=[]; p=0; f=sr//50; e=np.array([np.abs(x[i:i+f]).mean() for i in range(0,len(x),f)])        # pieces of up to 20 s, cut at the quietest moment
    while p<len(x):
        q=len(x) if len(x)-p<=22*sr else p+13*sr+int(np.argmin(np.convolve(e[(p+13*sr)//f:(p+21*sr)//f],np.ones(7),'same')))*f
        s=r.create_stream(); s.accept_waveform(sr,x[p:q]); r.decode_stream(s); new=True
        for k,t in zip(s.result.tokens,s.result.timestamps):
            if k[0] in ' ▁' or new: W.append([k.strip(' ▁'),p/sr+t]); new=False
            else: W[-1][0]+=k
        p=q
    S=open(a[3],encoding='utf8').read().split(); n=lambda s:re.sub(r"[^\w']",'',s.lower()); T=[None]*len(S)
    for tag,i,j,c,d in difflib.SequenceMatcher(None,[n(q) for q in S],[n(w) for w,_ in W],autojunk=False).get_opcodes():
        if tag!='equal': print('CHECK script',S[i:j],'heard',[w for w,_ in W[c:d]])
        for k in range(i,j): T[k]=W[c+k-i][1] if tag=='equal' or j-i==d-c else W[c][1]+(W[d-1][1]-W[c][1])*(k-i)/max(1,j-i) if d>c else None
    for k,q in enumerate(T):
        if q is None: T[k]=(T[k-1] if k else 0)+.2
    open('words.txt','w',encoding='utf8').write(' '.join(f'{w}@{t:.2f}' for w,t in zip(S,T))); print('%.2f s long'%(len(x)/sr)); print(open('words.txt',encoding='utf8').read())
