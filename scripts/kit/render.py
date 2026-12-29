"""Run in the project folder (it holds scene.js):
  render.py stills OUT 0.4,2.1,3.8 [--size 540x960]      test frames
  render.py frames OUT [--from A --to B] [--procs 2]     every frame of the video at 1080x1920, 30 fps. Safe to stop and restart: finished frames are kept
  render.py points                                       points.json: where scene.points(t) sits on screen, for labels that follow things

Rendering backend: --gpu auto (default) tries the real GPU first through
ANGLE (d3d11 on Windows, metal on macOS, vulkan/gl-egl on Linux), verifies
the WebGL renderer string is not SwiftShader/llvmpipe, and only then falls
back to SwiftShader on CPU. Same scene, same size, same JPEG quality either
way; the GPU path is typically 10-20x faster than SwiftShader, which is the
whole rendering bottleneck. --gpu off forces CPU, --gpu on fails instead of
falling back. The chosen renderer is printed on the first line."""
import sys,os,time,json,base64,argparse,subprocess,threading,http.server,platform
from playwright.sync_api import sync_playwright
K=os.path.dirname(os.path.abspath(__file__)); P=argparse.ArgumentParser(); P.add_argument('mode'); P.add_argument('out',nargs='?',default='fr'); P.add_argument('times',nargs='?'); P.add_argument('--size'); P.add_argument('--from',dest='a',type=int,default=0); P.add_argument('--to',dest='b',type=int); P.add_argument('--procs',type=int,default=1); P.add_argument('--step',type=int,default=1); P.add_argument('--off',type=int,default=0); P.add_argument('--aa',default='1'); P.add_argument('--gpu',choices=['auto','on','off'],default='auto'); A=P.parse_args()
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.json':'application/json'}
    def translate_path(s,p): p=p.split('?')[0]; return os.path.join(K,p[5:]) if p.startswith('/kit/') else os.path.join(os.getcwd(),p.lstrip('/'))
    def log_message(s,*a): pass
if A.mode=='frames' and A.procs>1:
    q=[subprocess.Popen([sys.executable,os.path.abspath(__file__),'frames',A.out,'--from',str(A.a),'--step',str(A.procs),'--off',str(i),'--aa',A.aa,'--gpu',A.gpu]+(['--to',str(A.b)] if A.b else [])+(['--size',A.size] if A.size else [])) for i in range(A.procs)]; sys.exit(max(x.wait() for x in q))
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
w,h=map(int,(A.size or ('540x960' if A.mode=='stills' else '1080x1920')).split('x'))
PROBE="""()=>{const c=document.createElement('canvas');const gl=c.getContext('webgl2')||c.getContext('webgl');if(!gl)return 'no-webgl';const e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}"""
def backends():
    s=platform.system()
    gpu=['d3d11','d3d11on12','gl'] if s=='Windows' else ['metal','gl'] if s=='Darwin' else ['vulkan','gl-egl','gl']
    out=[]
    if A.gpu!='off':
        for be in gpu: out.append((be,['--use-gl=angle','--use-angle='+be,'--ignore-gpu-blocklist','--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit']))
    if A.gpu!='on':
        out.append(('swiftshader',['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-vsync']))
    return out
with sync_playwright() as p:
    b=None; renderer=''; chosen=''
    for name,args in backends():
        # full Chromium/Chrome builds carry the GPU path; the headless shell often does not
        for kw in ({'channel':'chromium'},{'channel':'chrome'},{}):
            try:
                cand=p.chromium.launch(args=args,**kw)
                pg=cand.new_page(); renderer=str(pg.evaluate(PROBE)); pg.close()
            except Exception as x:
                err=x; continue
            software=any(k in renderer.lower() for k in ('swiftshader','llvmpipe','software','no-webgl'))
            if name!='swiftshader' and software:
                cand.close(); continue
            b=cand; chosen=name; break
        if b: break
    if not b: sys.exit('no browser/GPU backend worked: run setup.sh, or --gpu off for CPU (%s)'%err)
    print('renderer:',renderer,'| backend:',chosen,flush=True)
    g=b.new_page(viewport={'width':w,'height':h}); g.on('console',lambda m:print('page:',m.text[:600],flush=True) if m.type in('error','warning') and 'GPU stall' not in m.text else None); g.set_default_timeout(180000)
    g.goto(f'http://127.0.0.1:{srv.server_port}/kit/page.html?w={w}&h={h}&aa={A.aa}'); g.wait_for_function('window.ready||window.fail')
    f=g.evaluate('window.fail')
    if f: sys.exit('scene.js failed: '+f)
    dur=g.evaluate('window.DUR')
    if A.mode=='points':
        d={i:q for i in range(int(dur*30)+1) for q in[g.evaluate('t=>pts(t)',i/30)] if q}; json.dump(d,open('points.json','w')); print('points',len(d))
    else:
        os.makedirs(A.out,exist_ok=True)
        ts=[(float(x),'s_%07.2f'%float(x)) for x in A.times.split(',')] if A.mode=='stills' else [(i/30,'f_%05d'%i) for i in range(A.a,A.b or int(dur*30)) if i%A.step==A.off]
        ts=[(t,name) for t,name in ts if not (A.mode=='frames' and os.path.exists(f'{A.out}/{name}.jpg'))]
        n=0; s=time.time(); k=.94 if A.mode=='frames' else .9
        for i in range(0,len(ts),10):
            chunk=ts[i:i+10]
            urls=g.evaluate('([ts,k])=>shotBatch(ts,k)',[[t for t,_ in chunk],k])
            for (_,name),u in zip(chunk,urls):
                o=f'{A.out}/{name}.jpg'; open(o+'.tmp','wb').write(base64.b64decode(u.split(',',1)[1])); os.replace(o+'.tmp',o); n+=1
            if A.mode=='stills' or n%50<10: print(chunk[-1][1],'%.2f s/frame'%((time.time()-s)/n),flush=True)
        print('done',n,g.evaluate('info()'),'%.2f s/frame'%((time.time()-s)/max(1,n)),flush=True)
    b.close()
