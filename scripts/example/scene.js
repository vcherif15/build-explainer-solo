// WORKED EXAMPLE (13 s): "How would you get a house onto a tiny island?"  Copy this shape for a new video.
// A scene file exports DUR, update(t) and points(t). Rule: everything on screen is computed from t alone, no state between frames.
import * as K from 'kit'; const {V,PI,sin,cos,abs,max,min,atan2,clamp,lerp,rg,e,ease,out,back,bounce,rng,mat,Geo,inst,vis,scale,at,turn,showOnly,camera,Ground,Water,Clouds,island,scatter,Splash,Many}=K;
export const DUR=13.2;
const G=new Ground([[-200,9],[-40,3.2],[-14,2],[-3,1.4],[1,-.3],[8,-5],[36,-9],[100,-14],[600,-20]],{shape:island(60,4,19,17)}), W=new Water(G), clouds=new Clouds();
// ---- dressing (placed once, seeded)
scatter([K.palm(0),K.palm(1),K.tree(0)],46,R=>{const x=-R.range(12,70),y=R()<.75?R.range(9,80):R.range(-6.4,-4.8);return[x,y,G.h(x,y)-.1]});
scatter([K.palm(0),K.bush(0)],14,R=>{const x=R.range(52,69),y=R.range(9.5,13);return[x,y,G.h(x,y)-.1]},{seed:8});
scatter([0,1,2,3,4].map(k=>K.rock(k)),70,R=>{const x=R.range(6,85),y=R.range(-5.7,20);return abs(x-60)<9&&y<9&&y>-4?null:[x,y,G.h(x,y)]},{size:[.3,1.2],seed:4});
const FISH=Array.from({length:12},(_,i)=>[inst(K.fish([K.ORG,K.YEL,K.BLUE][i%3]),0,0,0,{s:1.2}),8+i*3.1,-5+(i*37%11),1+i%3]);
// ---- 0-5 s: scoop out the shore, drop the pillars
const EX=new K.Excavator(), SOILFX=new Splash(3,{m:K.DIRT,life:.7}), SPL=new Splash(10);
const PX=[8,18,28,38], PIL=PX.map(()=>inst(K.pillar(12))), PT=PX.map((_,i)=>3.1+i*.4);          // when each pillar lands: put these on the words
// ---- 5-8 s: road pieces swing in under the crane, one per beat
const DZ=3.2, dm=K.road(9.9), hk=K.craneHook(6,6), DECK=[0,1,2,3,4].map(()=>inst(dm)), HOOK=DECK.map(()=>inst(hk)), DT=DECK.map((_,i)=>6.1+i*.33), RAMP=[0,1].map(()=>inst(K.road(9.6)));
// ---- 8-10.5 s: a truck brings the house
const TR=K.truck().map(g=>inst(g)), HS=inst(K.house({w:5,d:4})), CARS=[K.BLUE,K.YEL,K.RED].map(c=>inst(K.car(c)));
const MAN=new K.Person(), X=inst(K.cross()), am=K.arrow(K.CYN,2.4), ARR=[0,1,2].map(()=>inst(am));
const MOVES=[[[0,[-7,-19,8],[-2.5,0,.6],44],[3.1,[12,-38,15],[17,0,-1],44],[5.4,[22,-46,17],[22,0,0],44],[8,[38,-46,17],[41,0,1],44],[9.7,[56,-36,13],[57,0,2.5],44],[11.2,[60,-25,8],[59,0,3.2],44],[13.2,[44,-84,36],[45,0,-3],46]]];
export function update(t){
  camera(t,MOVES); W.update(t); clouds.update(t); const ev=[];
  const on=showOnly(t,0,5.5,EX); EX.place(-6.5,-1.5,G.h(-6.5,-1.5)); EX.dig((t*.8)%1); SOILFX.update(t,on?[0,1,2,3].map(i=>[i*1.25+.45,-1,-1.8,1,.8]):[]);
  PIL.forEach((o,i)=>{const k=rg(t,PT[i]-.8,PT[i]);vis(o,k>0);at(o,PX[i],0,DZ-12.7+34*(1-out(k)));ev.push([PT[i]-.25,PX[i]-1,-2,0,1.6],[PT[i]-.2,PX[i]+1,2,0,1.6])});
  DECK.forEach((o,i)=>{const k=rg(t,DT[i]-.9,DT[i]),x=5+i*9.9,z=DZ+26*(1-out(k)),up=e(t,DT[i]+.15,DT[i]+1);vis(o,k>0);at(o,x,0,z);vis(HOOK[i],k>0&&up<1);at(HOOK[i],x,0,z+36*up)});
  RAMP.forEach((o,i)=>{const k=back(rg(t,7.5+i*.2,8+i*.2)),[a,b]=[[-9,0],[49,58]][i],za=i?DZ:G.h(-9)+.25,zb=i?G.h(58)+.3:DZ;vis(o,k>.01);at(o,(a+b)/2,0,(za+zb)/2-4*(1-k));turn(o,0,-atan2(zb-za,b-a),0)});
  const x=lerp(-14,59,e(t,7.9,9.8)),z=x>0&&x<49?DZ+.05:x<=0?lerp(G.h(-9)+.3,DZ,rg(x,-9,0)):lerp(DZ,G.h(58)+.35,rg(x,49,58)),tr=t>7.9;TR.forEach(o=>vis(o,tr));at(TR[0],x,0,z);at(TR[1],x-2.3,0,z+.98);
  let k=e(t,9.8,10.4);vis(HS,tr);at(HS,lerp(x-.9,60,k),lerp(0,6,k),lerp(z+1.1,G.h(60,6),k)+3*sin(PI*k));scale(HS,lerp(.55,1.25,k));
  CARS.forEach((o,i)=>{const c=(t*9+i*17)%46;vis(o,t>11&&c>1);at(o,c,i%2?1.5:-1.5,DZ+.05);turn(o,0,0,i%2?PI:0)});
  MAN.show(t>10.4);MAN.pose(lerp(57,59.5,e(t,10.4,11.3)),-3.4,G.h(58,-3.4),t>11.3?-1.2:0,{walk:t<11.3?t*9:0,k:1.35,wave:e(t,11.4,11.8)});
  k=back(rg(t,8.65,8.95))*(1-e(t,9.5,9.7));vis(X,k>.01);at(X,52,-3,7.5);scale(X,k*.5);
  ARR.forEach((o,i)=>{vis(o,t>3.7&&t<5.4);at(o,PX[i]+3,-7.3,-3.2-.5*sin(t*5+i));turn(o,0,PI/2,0)});
  FISH.forEach(([o,fx,fy,v],i)=>{const p=t*.3*v+i,q=fx+4*sin(p),z=lerp(-1.2,G.h(q,fy)+1,.5);vis(o,z>G.h(q,fy)+.5&&z<-.8);at(o,q,fy,z);turn(o,0,0,(cos(p)>0?0:PI)+.15*sin(t*9+i))});
  SPL.update(t,ev);
}
export const points=t=>t>11.4?{house:[60,6,G.h(60,6)+8.5]}:{};
