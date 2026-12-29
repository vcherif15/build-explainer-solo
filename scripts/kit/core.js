// Build-explainer kit: helpers. World axes: x = along the build, y = away from the camera, z = UP. Camera stands at negative y.
// Everything on screen is a pure function of time t (seconds), so any frame can be rendered on its own.
import * as THREE from 'three';
export { THREE };
export const V = (x,y,z)=>new THREE.Vector3(x,y,z), PI=Math.PI, sin=Math.sin, cos=Math.cos, abs=Math.abs, max=Math.max, min=Math.min, hypot=Math.hypot, atan2=Math.atan2;
// ---- timing
export const clamp=(x,a=0,b=1)=>max(a,min(b,x)), lerp=(a,b,k)=>a+(b-a)*k;
export const rg=(t,a,b)=>b>a?clamp((t-a)/(b-a)):+(t>=a);            // linear 0..1 between a and b
export const ease=x=>{x=clamp(x);return x*x*(3-2*x)}, e=(t,a,b)=>ease(rg(t,a,b));   // smooth 0..1
export const out=x=>1-(1-clamp(x))**3;                               // fast start, soft landing
export const back=x=>{x=clamp(x);return 1+2.9*(x-1)**3+1.9*(x-1)**2}; // pop with a small overshoot
export const bounce=x=>{x=clamp(x);if(x<.72)return (x/.72)**2;const y=(x-.72)/.28;return 1-.10*sin(PI*y)*(1-y)}; // drop and settle
export function track(keys,t){                                       // monotone cubic through [[time,[v,...]],...]: no overshoot
  const n=keys.length; if(t<=keys[0][0])return keys[0][1]; if(t>=keys[n-1][0])return keys[n-1][1];
  let i=0; while(keys[i+1][0]<=t)i++; const h=keys[i+1][0]-keys[i][0],u=(t-keys[i][0])/h;
  const m=(j,c)=>{if(j<=0||j>=n-1)return 0;const a=(keys[j][1][c]-keys[j-1][1][c])/(keys[j][0]-keys[j-1][0]),b=(keys[j+1][1][c]-keys[j][1][c])/(keys[j+1][0]-keys[j][0]);return a*b<=0?0:2*a*b/(a+b)};
  return keys[i][1].map((p,c)=>{const q=keys[i+1][1][c];return (2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*m(i,c)*h+(-2*u**3+3*u*u)*q+(u**3-u*u)*m(i+1,c)*h});
}
export function rng(seed){let a=(seed*2654435761)>>>0;const r=()=>{a=(a+0x6D2B79F5)>>>0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};r.range=(a,b)=>a+(b-a)*r();r.pick=a=>a[Math.floor(r()*a.length)];return r}
// ---- scene
export const scene=new THREE.Scene(), camera3=new THREE.PerspectiveCamera(46,9/16,.3,3000); camera3.up.set(0,0,1); scene.matrixWorldAutoUpdate=true;
// a tiling noise picture (r: soft clouds, g: fine grain, b: crossing light lines): one texture read replaces slow maths
function noiseTex(){
  const N=512,d=new Uint8Array(N*N*4),R=rng(7),val=(cells)=>{const g=Array.from({length:cells*cells},()=>R());return(x,y)=>{const u=x*cells,v=y*cells,i=Math.floor(u),j=Math.floor(v),a=ease(u-i),b=ease(v-j),q=(i,j)=>g[(j%cells)*cells+i%cells];return lerp(lerp(q(i,j),q(i+1,j),a),lerp(q(i,j+1),q(i+1,j+1),a),b)}};
  const o=[4,8,16,32].map(val),f=[48,96,170].map(val),C=9,p=Array.from({length:C*C},()=>[R(),R()]);
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N,v=y/N,k=(y*N+x)*4; d[k]=255*clamp((o[0](u,v)*.5+o[1](u,v)*.28+o[2](u,v)*.14+o[3](u,v)*.08-.5)*1.7+.5); d[k+1]=255*(f[0](u,v)*.45+f[1](u,v)*.33+f[2](u,v)*.22);
    const wx=u*C+(o[1](u,v)-.5)*.9,wy=v*C+(o[1](v,u)-.5)*.9,ci=Math.floor(wx),cj=Math.floor(wy);let a=9,b=9;for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const q=p[((cj+j+C)%C)*C+(ci+i+C)%C],D=hypot(ci+i+q[0]-wx,cj+j+q[1]-wy);if(D<a){b=a;a=D}else if(D<b)b=D} d[k+2]=255*(1-ease((b-a)/.10)); d[k+3]=255}
  const t=new THREE.DataTexture(d,N,N); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.magFilter=THREE.LinearFilter; t.minFilter=THREE.LinearMipmapLinearFilter; t.generateMipmaps=true; t.needsUpdate=true; return t}
export const NOISE=noiseTex();
export const U={uN:{value:NOISE},uSky:{value:new THREE.Color(.42,.72,.95)}};
// one material for everything solid: colour, grain, shine and glow are stored per vertex, so a detailed prop is a single draw call
function patch(m,alpha){ m.onBeforeCompile=s=>{ s.uniforms.uN=U.uN; s.uniforms.uSky=U.uSky;
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 fx; varying vec4 vFx; varying vec3 vW; varying vec3 vWn;')
   .replace('#include <project_vertex>','#include <project_vertex>\nvFx=fx; vec4 wp_=vec4(transformed,1.); mat3 nm_=mat3(modelMatrix);\n#ifdef USE_INSTANCING\nwp_=instanceMatrix*wp_; nm_=nm_*mat3(instanceMatrix);\n#endif\nvW=(modelMatrix*wp_).xyz; vWn=nm_*normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D uN; uniform vec3 uSky; varying vec4 vFx; varying vec3 vW; varying vec3 vWn;')
   .replace('#include <color_fragment>',`#include <color_fragment>
    vec3 wn=normalize(vWn);
    if(vFx.x>1.5){ float a=texture2D(uN,vec2(vW.x*.006,vW.z*.085)).r, b=texture2D(uN,vec2(vW.x*.03+.4,vW.z*.34)).r, c=texture2D(uN,vW.xz*.12).g; diffuseColor.rgb*=.42+.62*smoothstep(.22,.78,a*.6+b*.4)+.22*(c-.5); }
    else if(vFx.x>.001){ vec2 q=abs(wn.z)>.6?vW.xy:(abs(wn.y)>.6?vW.xz:vW.yz); float n=texture2D(uN,q*.045+vW.z*.03).r*.65+texture2D(uN,q*.21).g*.35; diffuseColor.rgb*=1.+vFx.x*(n-.52)*1.9; }`)
   .replace('#include <opaque_fragment>',`vec3 vd=normalize(cameraPosition-vW); float fr=pow(1.-max(dot(vd,wn),0.),3.);
    if(vFx.y>.001){ vec3 rr=reflect(-vd,wn); vec3 sk=mix(vec3(.16,.22,.26),uSky*1.25,smoothstep(-.25,.35,rr.z)); outgoingLight=mix(outgoingLight,sk,vFx.y*(.22+.6*fr)); }
    outgoingLight+=vFx.z*diffuseColor.rgb;
    #include <opaque_fragment>`)}; m.customProgramCacheKey=()=>'kit'+alpha; return m}
export const SOLID=patch(new THREE.MeshLambertMaterial({vertexColors:true}),1), GLASSY={};
const glassy=a=>GLASSY[a]??=patch(new THREE.MeshLambertMaterial({vertexColors:true,transparent:true,opacity:a,depthWrite:false,side:THREE.DoubleSide}),a);
// colours are 0..1 as you see them. grain = mottled texture 0..1 (2 = soil layers), shine 0..1, glow 0..2, alpha <1 = see-through
export const mat=(col,{grain=0,shine=0,glow=0,alpha=1}={})=>{const c=new THREE.Color().setRGB(...col,THREE.SRGBColorSpace);return{c:[c.r,c.g,c.b],fx:[grain,shine,glow,0],alpha}};
export const tint=(m,k)=>({...m,c:m.c.map(v=>v*k)});
// ---- geometry: collect primitives into ONE mesh per prop
const rotM=r=>new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...r,'ZYX'));
export class Geo{
  constructor(){this.b=new Map()}
  tri(p,n,m,M){let k=this.b.get(m.alpha);if(!k)this.b.set(m.alpha,k={p:[],n:[],c:[],f:[]}); const N=M&&new THREE.Matrix3().getNormalMatrix(M); for(let i=0;i<p.length;i++){let a=V(...p[i]),b=V(...n[i]);if(M){a.applyMatrix4(M);b.applyMatrix3(N).normalize()} k.p.push(a.x,a.y,a.z);k.n.push(b.x,b.y,b.z);k.c.push(...m.c);k.f.push(...m.fx)} return this}
  face(vs,m,M){const a=V(...vs[0]),n=V(...vs[1]).sub(a).cross(V(...vs[2]).sub(a)).normalize().toArray(),p=[];for(let i=1;i<vs.length-1;i++)p.push(vs[0],vs[i],vs[i+1]);return this.tri(p,p.map(()=>n),m,M)}
  add(vs,fs,m,M){for(const f of fs)this.face(f.map(i=>vs[i]),m,M);return this}
  box(c,d,m,rot,taper=1){const [x,y,z]=d.map(v=>v/2),a=x*taper,b=y*taper,M=new THREE.Matrix4().makeTranslation(...c);if(rot)M.multiply(rotM(rot));  // c centre, d full size, taper scales the top
    return this.add([[-x,-y,-z],[x,-y,-z],[x,y,-z],[-x,y,-z],[-a,-b,z],[a,-b,z],[a,b,z],[-a,b,z]],[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],m,M)}
  cyl(c,r,h,m,{n=18,r2=r,axis='Z',rot}={}){const M=new THREE.Matrix4().makeTranslation(...c);if(rot)M.multiply(rotM(rot));if(axis=='X')M.multiply(rotM([0,PI/2,0]));if(axis=='Y')M.multiply(rotM([PI/2,0,0]));
    const R=(q,z,i)=>[q*cos(2*PI*i/n),q*sin(2*PI*i/n),z],N=i=>V(cos(2*PI*i/n),sin(2*PI*i/n),(r-r2)/h).normalize().toArray(),lo=[],hi=[];
    for(let i=0;i<n;i++){this.tri([R(r,-h/2,i),R(r,-h/2,i+1),R(r2,h/2,i+1),R(r,-h/2,i),R(r2,h/2,i+1),R(r2,h/2,i)],[N(i),N(i+1),N(i+1),N(i),N(i+1),N(i)],m,M);lo.unshift(R(r,-h/2,i));hi.push(R(r2,h/2,i))}
    if(r>.001)this.face(lo,m,M);if(r2>.001)this.face(hi,m,M);return this}
  ico(c,r,m,{sub=2,jit=0,seed=0,sq=[1,1,1],flat=false}={}){          // ball; jit>0 and flat = rock; sq squashes it
    const g=new THREE.IcosahedronGeometry(1,sub),P=g.attributes.position,R=rng(seed+1),o=[R()*9,R()*9,R()*9],w=i=>{const x=P.getX(i),y=P.getY(i),z=P.getZ(i),k=1+jit*(sin(x*2.7+o[0])+sin(y*3.1+o[1])+sin(z*2.9+o[2]))/2+jit*.35*sin(x*13+y*17+z*11+o[0]);return[[c[0]+x*k*r*sq[0],c[1]+y*k*r*sq[1],c[2]+z*k*r*sq[2]],V(x/sq[0],y/sq[1],z/sq[2]).normalize().toArray()]};
    for(let i=0;i<P.count;i+=3){const a=[w(i),w(i+1),w(i+2)];flat?this.face(a.map(q=>q[0]),m):this.tri(a.map(q=>q[0]),a.map(q=>q[1]),m)}return this}
  scaled(k){for(const b of this.b.values())b.p=b.p.map(v=>v*k);return this}
  parts(){return this.done??=[...this.b].map(([al,k])=>{const g=new THREE.BufferGeometry();for(const[n,a,s]of[['position',k.p,3],['normal',k.n,3],['color',k.c,3],['fx',k.f,4]])g.setAttribute(n,new THREE.Float32BufferAttribute(a,s));return[g,al<1?glassy(al):SOLID,al]})}
}
// put a copy of a prop in the world. Copies share their geometry
export function inst(geo,x=0,y=0,z=0,{rot=[0,0,0],s=1}={}){const o=new THREE.Group();for(const[g,m,al]of geo.parts()){const k=new THREE.Mesh(g,m);k.castShadow=al>=1;k.receiveShadow=al>=1;k.renderOrder=al<1?3:0;o.add(k)}o.position.set(x,y,z);o.rotation.set(...rot,'ZYX');Array.isArray(s)?o.scale.set(...s):o.scale.setScalar(s);scene.add(o);return o}
export const vis=(o,on)=>{o.visible=!!on}, scale=(o,k)=>o.scale.setScalar(max(.001,k)), at=(o,x,y,z)=>o.position.set(x,y,z), turn=(o,x,y,z)=>o.rotation.set(x,y,z,'ZYX');
// hundreds of the same thing (rocks, droplets, bricks) as one draw call. set(i,x,y,z,rx,ry,rz,s) every frame, hide(i) to drop one
export class Many{constructor(geo,n){const[g,m,al]=geo.parts()[0];this.m=new THREE.InstancedMesh(g,m,n);this.m.castShadow=al>=1;this.m.receiveShadow=al>=1;this.m.frustumCulled=false;this.d=new THREE.Object3D();this.d.rotation.order='ZYX';this.n=n;scene.add(this.m);for(let i=0;i<n;i++)this.hide(i)}
  set(i,x,y,z,rx=0,ry=0,rz=0,s=1){const d=this.d;d.position.set(x,y,z);d.rotation.set(rx,ry,rz,'ZYX');Array.isArray(s)?d.scale.set(...s):d.scale.setScalar(s);d.updateMatrix();this.m.setMatrixAt(i,d.matrix);this.m.instanceMatrix.needsUpdate=true}
  hide(i){this.set(i,0,0,-9999,0,0,0,.0001)} show(on){this.m.visible=!!on}}
export function beam(o,a,b,r=1){a=V(...a);const d=V(...b).sub(a),L=max(d.length(),1e-4);o.position.copy(a);o.quaternion.setFromUnitVectors(V(0,0,1),d.clone().divideScalar(L));o.scale.set(r,r,L)}  // stretch rod() from a to b
export const rod=(m,n=10)=>new Geo().cyl([0,0,.5],1,1,m,{n});
// ---- light, sky, camera
const sun=new THREE.DirectionalLight(0xfff1dc,2.9),hemi=new THREE.HemisphereLight(0xd6ecff,0xc9bda8,1.35), fill=new THREE.DirectionalLight(0xe8f1ff,.95); fill.position.set(.35,-1,.25); hemi.position.set(0,0,1); sun.castShadow=true; sun.shadow.mapSize.set(3072,3072); sun.shadow.bias=-.0004; sun.shadow.normalBias=.05; sun.shadow.radius=1.6; scene.add(sun,sun.target,hemi,fill);
const skyM=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{a:{value:new THREE.Color()},b:{value:new THREE.Color()},c:{value:new THREE.Color()},st:{value:0}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'uniform vec3 a,b,c;uniform float st;varying vec3 d;float h(vec3 p){return fract(sin(dot(p,vec3(12.98,78.2,37.7)))*43758.5);}void main(){vec3 n=normalize(d);float z=n.z;vec3 k=mix(a,b,smoothstep(-.02,.14,z));k=mix(k,c,smoothstep(.1,.6,z));if(st>.5){vec3 g=n*90.;vec3 i=floor(g);float r=h(i);k+=step(.988,r)*smoothstep(.45,.1,length(fract(g)-.5));}gl_FragColor=vec4(k,1.);\n#include <colorspace_fragment>\n}'});
const dome=new THREE.Mesh(new THREE.SphereGeometry(2400,32,24),skyM); dome.frustumCulled=false; dome.renderOrder=-10; scene.add(dome); scene.fog=new THREE.Fog(0xffffff,140,900);
const day=[[.74,.90,.98],[.45,.77,.97],[.12,.45,.90]]; const C3=c=>new THREE.Color().setRGB(...c,THREE.SRGBColorSpace);
export function sky(low,mid,top){day[0]=low;day[1]=mid;day[2]=top;weather(0)}
export function weather(dark=0,flash=0,space=0){                      // dark 0 sunny .. 1 storm; flash = lightning; space 1 = black sky with stars
  const D=[[.40,.47,.53],[.27,.34,.41],[.17,.22,.29]],S=[[.03,.05,.13],[.02,.03,.09],[.01,.015,.05]];['a','b','c'].forEach((k,i)=>skyM.uniforms[k].value.copy(C3(day[i])).lerp(C3(D[i]),dark).lerp(C3(S[i]),space).addScalar(flash*.5));
  skyM.uniforms.st.value=space; scene.fog.color.copy(skyM.uniforms.a.value); scene.fog.near=space?5000:140; scene.fog.far=space?9000:900; U.uSky.value.copy(skyM.uniforms.b.value); sun.intensity=lerp(2.9,.8,dark)+4*flash; hemi.intensity=lerp(1.35,.95,dark)+flash; fill.intensity=lerp(.95,.45,dark)}
weather(0); export const CAM=V(0,-40,15);
export function camera(t,moves,shake=0){                              // moves = [move,move..]; a new move is a hard cut; move = [[time,[px,py,pz],[tx,ty,tz],verticalFov],...]
  const m=moves.filter(m=>t>=m[0][0]-1e-6).pop()||moves[0],v=track(m.map(([a,p,q,f=46])=>[a,[...p,...q,f]]),t); CAM.set(v[0]+sin(t*9.1)*shake,v[1],v[2]+sin(t*11.3)*shake); const T=V(v[3],v[4],v[5]);
  camera3.position.copy(CAM); camera3.fov=v[6]; camera3.lookAt(T); camera3.updateProjectionMatrix(); camera3.updateMatrixWorld(); dome.position.copy(CAM);
  const r=clamp(CAM.distanceTo(T)*.85,14,120),sc=sun.shadow.camera,px=r/16,s=q=>Math.round(q/px)*px; sun.target.position.set(s(T.x),s(T.y),0); sun.position.set(s(T.x)-r*.62,s(T.y)-r*.95,r*1.75); sc.left=sc.bottom=-r;sc.right=sc.top=r;sc.near=1;sc.far=r*4.5;sc.updateProjectionMatrix()}
export const showOnly=(t,a,b,...o)=>{const on=t>=a&&t<b;o.flat().forEach(q=>q.show?q.show(on):vis(q,on));return on};   // visible while a<=t<b
