import {T,W,H,cl,mix,ss,out,inn,back,key,seed,rnd,fbm,noise,text3,canvasTex,std,glow,noiseNormal,loft,smoothStations,finGeo,makeBubble,points,TextGeometry,font} from './lib.js';
export const R=.17; // cable radius
export const cz=x=>.45*Math.sin(x*.32)+.12*Math.sin(x*.9+1);
const raw=(x,z)=>.55*fbm(x*.22+4,z*.22+2,3)+.13*fbm(x*1.1,z*1.1,3);
export const ground=(x,z)=>{const d=Math.abs(z-cz(x)),q=ss(.2,2.6,d);return mix(.35*raw(x*.6,0),raw(x,z)+.32*ss(2.5,9,d)*Math.max(0,1+raw(x*.7+9,z*.7)*2.),q)-.05*Math.exp(-d*d*14)-.75*ss(2.0,4.2,z)*ss(8,5,Math.abs(x))};
export const cy=x=>.35*raw(x*.6,0)+R*.72;
export function sea(){
  const s=new T.Scene();s.background=new T.Color('#01060f');s.fog=new T.FogExp2('#020a18',.105);
  const nm=noiseNormal(256,7,2.2);nm.repeat.set(26,26);
  { const g=new T.PlaneGeometry(64,44,300,210);g.rotateX(-Math.PI/2);const p=g.attributes.position,c=new Float32Array(p.count*3);
    for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);p.setY(i,ground(x,z));const k=.75+.5*fbm(x*.8+20,z*.8,3);c[i*3]=.42*k;c[i*3+1]=.40*k;c[i*3+2]=.38*k}
    g.setAttribute('color',new T.BufferAttribute(c,3));g.computeVertexNormals();
    s.add(new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:.95,normalMap:nm,normalScale:new T.Vector2(.9,.9)})))}
  // rocks
  seed(11);{const g=new T.IcosahedronGeometry(1,3),p=g.attributes.position;for(let i=0;i<p.count;i++){const v=new T.Vector3().fromBufferAttribute(p,i),k=1+.42*fbm(v.x*1.6+v.z,v.y*1.6-v.z*.7,4);p.setXYZ(i,v.x*k,v.y*k*.75,v.z*k)}g.computeVertexNormals();
    const m=new T.InstancedMesh(g,std('#4a4846',.95,0,{normalMap:nm}),150),o=new T.Object3D();for(let i=0;i<150;i++){const x=rnd()*50-25,sd=rnd()<.5?-1:1,z=cz(x)+sd*(.75+Math.pow(rnd(),1.4)*13),k=.06+Math.pow(rnd(),3.2)*(Math.abs(z)>4?1.3:.35);
      o.position.set(x,ground(x,z)+k*.15,z);o.rotation.set(rnd()*6,rnd()*6,rnd()*6);o.scale.setScalar(k);o.updateMatrix();m.setMatrixAt(i,o.matrix)}s.add(m)}
  // glowing sea-floor polyps
  {const g=new T.SphereGeometry(1,8,6),m=new T.InstancedMesh(g,glow('#39c6ff',1.5),220),o=new T.Object3D();for(let i=0;i<220;i++){const a=Math.floor(rnd()*26),x=(noise(a*3.1,1)*22)+rnd()*1.6,z=cz(x)+(noise(a*1.7,5)>0?1:-1)*(1.4+Math.abs(noise(a,9))*9)+rnd()*1.5;o.position.set(x,ground(x,z)+.05+rnd()*.12,z);o.scale.setScalar(.008+rnd()*.02);o.updateMatrix();m.setMatrixAt(i,o.matrix)}s.add(m)}
  // cable
  class C extends T.Curve{getPoint(u,o=new T.Vector3()){const x=mix(-30,30,u);return o.set(x,cy(x),cz(x))}}
  const cu={time:{value:0},on:{value:1},cut:{value:99},seen:{value:1}};
  const cg=new T.TubeGeometry(new C(),700,R,22,false),cm=std('#15171b',.42,.15,{normalMap:nm,normalScale:new T.Vector2(.12,.12)});
  cm.onBeforeCompile=h=>{Object.assign(h.uniforms,cu);h.vertexShader=h.vertexShader.replace('#include <common>','#include <common>\nvarying float vx;varying float va;').replace('#include <begin_vertex>','#include <begin_vertex>\nvx=position.x;va=uv.y;');
    h.fragmentShader=h.fragmentShader.replace('#include <common>','#include <common>\nvarying float vx;varying float va;uniform float time,on,cut,seen;').replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
     float f1=fract(vx*.105-time*.62),f2=fract(vx*.085-time*.83+.45),f3=fract(-vx*.095-time*.7+.2);
     float pl=pow(f1,22.)*2.4+pow(f2,30.)*2.2;float pb=pow(f3,26.)*1.9;float band=smoothstep(.05,.0,abs(fract(va*2.+.12)-.5)-.085);
     float al=on*(1.-step(cut,vx));totalEmissiveRadiance+=al*seen*(vec3(1.,.36,.06)*(pl*(.55+1.8*band)+.09*band)+vec3(.12,.42,1.)*pb*(.4+1.6*band));`)};
  const cable=new T.Mesh(cg,cm);s.add(cable);
  const pls=[0,1,2].map(i=>{const l=new T.PointLight(i<2?'#ff7422':'#3d86ff',0,7,1.8);s.add(l);return l});
  // giant letters
  const lm=std('#f4f6fa',.35,.1,{emissive:'#ff7a1a',emissiveIntensity:0});const letters=new T.Group();[['THE',1.0,1.62],['INTERNET',1.0,.42]].forEach(([w,z,y])=>{const m=text3(w,z,.34,lm,.035);m.position.y=y;letters.add(m)});s.add(letters);letters.visible=false;
  // garden hose
  const hose=new T.Group();{const cv=new T.CatmullRomCurve3([[-7,.2,.9],[-4,.2,.75],[-1.8,.17,.62],[0,.17,.6],[1.2,.17,.6]].map(p=>new T.Vector3(...p)));
    const tx=canvasTex(16,128,(c,w,h)=>{c.fillStyle='#1f9a44';c.fillRect(0,0,w,h);c.fillStyle='#f4d21f';for(const y of [14,46,78,110])c.fillRect(0,y,w,7)});tx.wrapS=tx.wrapT=T.RepeatWrapping;
    hose.add(new T.Mesh(new T.TubeGeometry(cv,120,R,20),new T.MeshStandardMaterial({map:tx,roughness:.4})));
    const br=std('#d9a441',.25,.9,{emissive:'#6b4310',emissiveIntensity:.5});const c=(r1,r2,l,x)=>{const m=new T.Mesh(new T.CylinderGeometry(r1,r2,l,24),br);m.rotation.z=-Math.PI/2;m.position.set(x,.17,.6);hose.add(m)};c(.23,.23,.28,1.32);c(.19,.21,.1,1.5);c(.13,.18,.55,1.8);c(.17,.13,.14,2.14)}
  s.add(hose);hose.visible=false;
  // bubble + dust ring
  const bub=makeBubble();s.add(bub);
  const dust=points(260,()=>{const a=rnd()*6.28,r=Math.sqrt(rnd());return [Math.cos(a)*r,rnd()*.5,Math.sin(a)*r]},.055,'#a8876a',.55);s.add(dust);dust.visible=false;
  // fish
  const fish=[];{const b=loft(smoothStations([[-.5,0,.02,.02],[-.3,0,.09,.05],[0,0,.15,.08],[.3,0,.12,.07],[.5,.0,.02,.02]],14),12,'#5b7ea0','#d5e2ea'),m=new T.MeshStandardMaterial({vertexColors:true,roughness:.35,metalness:.3}),tl=finGeo([[-.42,0],[-.72,.17],[-.64,0],[-.72,-.17]],.02);
    seed(5);for(let i=0;i<16;i++){const g=new T.Group();g.add(new T.Mesh(b,m));const t=new T.Mesh(tl,std('#7e9bb5',.4));g.add(t);g.scale.setScalar(.22+rnd()*.14);g.userData={a:rnd()*6.28,r:.5+rnd()*1.1,y:rnd()*1.1,sp:.6+rnd()*.7,t};s.add(g);fish.push(g)}}
  // shark
  const shark=new T.Group();{const st=smoothStations([[-3,.12,.05,.03],[-2.5,.1,.13,.08],[-1.6,.06,.32,.24],[-.5,.02,.55,.46],[.5,0,.62,.55],[1.3,.0,.52,.5],[1.95,.06,.34,.36],[2.4,.12,.15,.17],[2.55,.14,.02,.03]],60);
    const g=loft(st,30,'#4a637c','#dde6ea',-.12);g.userData.o=g.attributes.position.array.slice();const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.5,metalness:.05});const b=new T.Mesh(g,m);shark.add(b);shark.userData.b=b;
    const fm=std('#435a72',.55);const add=(pts,pos,rot,th=.09)=>{const f=new T.Mesh(finGeo(pts,th),fm);f.position.set(...pos);f.rotation.set(...rot);shark.add(f);return f};
    add([[.35,0],[-.15,.55],[-.55,.95],[-.5,.45],[-.45,0]],[.15,.52,0],[0,0,0]);add([[.12,0],[-.1,.18],[-.22,.26],[-.2,0]],[-1.75,.3,0],[0,0,0],.05);
    add([[.3,0],[-.1,.75],[-.7,1.35],[-.55,.6],[-.35,0]],[.75,-.25,.42],[1.95,0,0]);add([[.3,0],[-.1,.75],[-.7,1.35],[-.55,.6],[-.35,0]],[.75,-.25,-.42],[-1.95,0,0]);
    const tail=new T.Group();const tf=new T.Mesh(finGeo([[.25,.0],[-.2,.5],[-.75,1.15],[-.5,.4],[-.32,.05],[-.45,-.25],[-.62,-.62],[-.1,-.32]],.07),fm);tail.add(tf);tail.position.set(-2.9,.12,0);shark.add(tail);shark.userData.tail=tail;
    for(const z of [1,-1]){const e=new T.Mesh(new T.SphereGeometry(.062,16,12),std('#05070a',.08,.1));e.position.set(1.86,.16,z*.335);shark.add(e);const gl=new T.Mesh(new T.SphereGeometry(.015,8,6),glow('#ffffff',2));gl.position.set(1.885,.185,z*.392);shark.add(gl);
      for(let i=0;i<5;i++){const q=new T.Mesh(new T.CapsuleGeometry(.012,.3-.02*Math.abs(i-2),3,6),std('#26384a',.9));q.position.set(1.12-i*.1,.0,z*(.505+.006*i));q.rotation.set(z*.12,0,.16);shark.add(q)}
      const mo=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([new T.Vector3(2.38,-.03,z*.1),new T.Vector3(2.15,-.1,z*.24),new T.Vector3(1.85,-.17,z*.33),new T.Vector3(1.66,-.13,z*.4)]),16,.011,5),std('#1d2a36',.9));shark.add(mo)}}
  s.add(shark);shark.visible=false;
  // anchor + chain
  const anchor=new T.Group();{const m=std('#5d4a40',.6,.75,{normalMap:nm,normalScale:new T.Vector2(.5,.5)});const cyl=(r,l)=>new T.CylinderGeometry(r,r*1.1,l,20);const a=new T.Mesh(cyl(.13,2.5),m);a.position.y=1.35;anchor.add(a);const st=new T.Mesh(cyl(.09,1.5),m);st.rotation.z=Math.PI/2;st.position.y=2.25;anchor.add(st);
    for(const x of [-.78,.78]){const b=new T.Mesh(new T.SphereGeometry(.14,14,10),m);b.position.set(x,2.25,0);anchor.add(b)}
    const ring=new T.Mesh(new T.TorusGeometry(.26,.07,12,28),m);ring.position.y=2.82;anchor.add(ring);
    const arm=new T.Mesh(new T.TorusGeometry(1.15,.15,14,40,Math.PI*.86),m);arm.rotation.z=Math.PI+Math.PI*.07;arm.position.y=1.2;anchor.add(arm);
    for(const x of [-1,1]){const f=new T.Mesh(new T.ConeGeometry(.3,.62,4),m);f.scale.z=.45;f.position.set(x*1.13,1.12,0);f.rotation.z=-x*.12;anchor.add(f)}
    for(let i=0;i<26;i++){const l=new T.Mesh(new T.TorusGeometry(.13,.042,8,16),m);l.scale.y=1.45;l.position.y=3.2+i*.29;l.rotation.y=i%2?Math.PI/2:0;anchor.add(l)}}
  s.add(anchor);anchor.visible=false;
  const sparks=points(320,()=>{const a=rnd()*6.28,b=rnd()*2.6-.6,v=.4+rnd()*1.8;return [Math.cos(a)*v,b*v*.7,Math.sin(a)*v]},.05,'#ff9a3c',2.4);s.add(sparks);sparks.visible=false;
  // light shafts are none down here; just faint ambient and marine snow
  const hemi=new T.HemisphereLight('#2a5a8f','#0a0f18',.55);s.add(hemi);const key1=new T.DirectionalLight('#5fa0e0',.55);key1.position.set(-3,8,-5);s.add(key1);
  const spot=new T.PointLight('#a9d0ff',0,14,1.6);s.add(spot);const flash=new T.PointLight('#ffb060',0,14,1.6);s.add(flash);
  seed(3);const snow=points(900,()=>[rnd()*14,rnd()*8,rnd()*14],.03,'#8fb6d8',.5);snow.material.uniforms.box.value.set(14,8,14);s.add(snow);
  return {s,cu,cable,pls,letters,lm,hose,bub,dust,fish,shark,anchor,sparks,hemi,key1,spot,flash,snow};
}
export function seaTick(S,t,cam,o={}){ // cable pulses + snow
  const on=o.on??1,dim=o.dim??1;S.cu.time.value=t;S.cu.on.value=on;S.cu.cut.value=o.cut??99;
  const near=o.near??cam.position.x;
  [[.105,.62,0,1],[.085,.83,.45,1],[.095,.7,.2,-1]].forEach(([k,w,ph,d],i)=>{ // pulse head where fract==1
    const base=d>0?(t*w-ph)/k:-(t*w-ph)/k,per=1/k;let x=base+Math.round((near-base)/per)*per;const l=S.pls[i];l.position.set(x,cy(x)+.42,cz(x)+.3);l.intensity=on*(x>(o.cut??99)?0:1)*7*ss(per*.5,per*.4,Math.abs(x-near))});
  S.hemi.intensity=.55*dim*(o.amb??1);S.key1.intensity=.55*dim*(o.amb??1);
  S.snow.material.uniforms.off.value.set(t*.12,-t*.16,t*.05);S.snow.material.uniforms.org.value.copy(cam.position);
}
export function sharkSwim(S,t){const b=S.shark.userData.b,p=b.geometry.attributes.position,o=b.geometry.userData.o;for(let i=0;i<p.count;i++){const x=o[i*3],k=Math.pow(cl((1.2-x)/4.2),1.6)*.55;p.array[i*3+2]=o[i*3+2]+Math.sin(t*5+x*1.1)*k}p.needsUpdate=true;b.geometry.computeVertexNormals();
  const tl=S.shark.userData.tail,x=-2.9,k=Math.pow(cl((1.2-x)/4.2),1.6)*.55;tl.position.z=Math.sin(t*5+x*1.1)*k;tl.rotation.y=-Math.cos(t*5+x*1.1)*.55}
export function fishTick(S,t,c,scare){S.fish.forEach((f,i)=>{const u=f.userData,a=u.a+t*u.sp*.55,r=u.r*1.5+scare*(2.5+u.sp*3.5);const x=c[0]+Math.cos(a)*r,z=c[2]+Math.sin(a)*r*.8-.3,y=c[1]+u.y*.9+.1*Math.sin(t*2+i)+scare*u.y*.9;f.position.set(x,y,z);f.rotation.y=-a-Math.PI/2-scare*1.1;u.t.rotation.y=.5*Math.sin(t*16+i)})}
