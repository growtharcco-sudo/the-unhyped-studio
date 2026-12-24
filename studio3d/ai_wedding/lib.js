import * as T from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { T, TextGeometry, RoundedBoxGeometry };
export const W=1080,H=1920;
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
export const mix=(a,b,q)=>a+(b-a)*q;
export const ss=(a,b,x)=>{const q=cl((x-a)/(b-a));return q*q*(3-2*q)};
export const out=(a,b,x)=>{const q=cl((x-a)/(b-a));return 1-Math.pow(1-q,3)};
export const inn=(a,b,x)=>{const q=cl((x-a)/(b-a));return q*q*q};
export const back=(a,b,x)=>{const q=cl((x-a)/(b-a))-1;return 1+2.4*q*q*q+1.4*q*q};
// smooth keyframes: [[t, v or [x,y,z]], ...]  monotone-ish catmull rom
export function key(t,ks){
  if(t<=ks[0][0])return ks[0][1]; const n=ks.length; if(t>=ks[n-1][0])return ks[n-1][1];
  let i=0; while(t>ks[i+1][0])i++;
  const [t0,a]=ks[i],[t1,b]=ks[i+1],h=t1-t0,q=(t-t0)/h;
  const f=(p0,p1,p2,p3,ta,td)=>{const m1=i>0?(p2-p0)/(t1-ta)*h:0,m2=i<n-2?(p3-p1)/(td-t0)*h:0;
    const q2=q*q,q3=q2*q;return (2*q3-3*q2+1)*p1+(q3-2*q2+q)*m1+(-2*q3+3*q2)*p2+(q3-q2)*m2};
  const P=ks[i-1]||ks[i],N=ks[i+2]||ks[i+1];
  if(typeof a==='number')return f(P[1],a,b,N[1],P[0],N[0]);
  return a.map((_,j)=>f(P[1][j],a[j],b[j],N[1][j],P[0],N[0]));
}
let sd=1; export const seed=s=>{sd=s}; export const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const hs=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)};
export function noise(x,y){const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
  return mix(mix(hs(i,j),hs(i+1,j),u),mix(hs(i,j+1),hs(i+1,j+1),u),v)*2-1}
export function fbm(x,y,o=4){let a=.5,s=0;for(let k=0;k<o;k++){s+=a*noise(x,y);x=x*2.03+7.1;y=y*2.03+3.7;a*=.5}return s}
export let font; export async function loadFont(){const j=await new TTFLoader().loadAsync('./inter-900.ttf');font=new Font(j);
  for(const [n,w,f] of [['Inter',900,'inter-900'],['Inter',800,'inter-800'],['Inter',600,'inter-600'],['Plex',600,'plex-mono-semibold']]){
    const ff=new FontFace(n,`url(./${f}.ttf)`,{weight:String(w)});await ff.load();document.fonts.add(ff)}}
export function text3(s,size,depth,mat,bevel=.02){const g=new TextGeometry(s,{font,size,depth,curveSegments:8,bevelEnabled:bevel>0,bevelThickness:bevel,bevelSize:bevel*.7,bevelSegments:3});
  g.computeBoundingBox();const b=g.boundingBox;g.translate(-(b.max.x+b.min.x)/2,0,-depth/2);return new T.Mesh(g,mat)}
export function canvasTex(w,h,draw,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
  const t=new T.CanvasTexture(c);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t}
export const std=(color,rough=.6,metal=0,extra={})=>new T.MeshStandardMaterial({color,roughness:rough,metalness:metal,...extra});
export const glow=(color,k=1,o={})=>{const m=new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(k),...o});m.toneMapped=false;return m};
// tiling normal map from noise
export function noiseNormal(n=256,sc=6,str=2){const h=new Float32Array(n*n);
  const per=(x,y)=>{const u=x/n,v=y/n;const f=(a,b)=>fbm(a*sc+3,b*sc+9,5);return (f(u,v)*(1-u)*(1-v)+f(u-1,v)*u*(1-v)+f(u,v-1)*(1-u)*v+f(u-1,v-1)*u*v)};
  for(let y=0;y<n;y++)for(let x=0;x<n;x++)h[y*n+x]=per(x,y);
  const d=new Uint8Array(n*n*4);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const dx=(h[y*n+(x+1)%n]-h[y*n+(x+n-1)%n])*n*str*.02,dy=(h[((y+1)%n)*n+x]-h[((y+n-1)%n)*n+x])*n*str*.02;
    const l=Math.hypot(dx,dy,1),i=(y*n+x)*4;d[i]=(-dx/l*.5+.5)*255;d[i+1]=(-dy/l*.5+.5)*255;d[i+2]=(1/l*.5+.5)*255;d[i+3]=255}
  const t=new T.DataTexture(d,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
// loft a creature body: st=[[x, cy, ry, rz], ...]; returns geometry with countershading
export function loft(st,seg=22,top='#33475f',bot='#c9d3da',split=-.15){const pos=[],col=[],idx=[],ct=new T.Color(top),cb=new T.Color(bot),n=st.length;
  for(let i=0;i<n;i++)for(let j=0;j<=seg;j++){const a=j/seg*Math.PI*2,s=Math.sin(a),c=Math.cos(a);const [x,cy,ry,rz]=st[i];pos.push(x,cy+s*ry,c*rz);
    const q=ss(split-.25,split+.25,s),k=cb.clone().lerp(ct,q);col.push(k.r,k.g,k.b)}
  for(let i=0;i<n-1;i++)for(let j=0;j<seg;j++){const a=i*(seg+1)+j,b=a+seg+1;idx.push(a,b,a+1,b,b+1,a+1)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();return g}
export function smoothStations(raw,n=40){const c=[1,2,3].map(k=>new T.SplineCurve(raw.map(r=>new T.Vector2(r[0],r[k]))));
  const o=[];for(let i=0;i<=n;i++){const u=i/n,p=c.map(q=>q.getPoint(u));o.push([p[0].x,p[0].y,Math.max(.001,p[1].y),Math.max(.001,p[2].y)])}return o}
export function finGeo(pts,th=.05){const s=new T.Shape();s.moveTo(...pts[0]);s.splineThru(pts.slice(1).map(p=>new T.Vector2(...p)));s.closePath();
  const g=new T.ExtrudeGeometry(s,{depth:th*.2,bevelEnabled:true,bevelThickness:th*.4,bevelSize:th*.4,bevelSegments:2,curveSegments:10});g.translate(0,0,-th*.1);return g}
export function bubbleShape(w,h,r,tail=true){const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);
  if(tail){s.lineTo(x+w-r*.95,y);s.quadraticCurveTo(x+w-r*.2,y-.02,x+w+r*.28,y-r*.18);s.quadraticCurveTo(x+w-r*.02,y+r*.25,x+w,y+r*.9)}else{s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r)}
  s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
export function heartShape(s=1){const h=new T.Shape();h.moveTo(0,-.45*s);h.bezierCurveTo(-.75*s,.05*s,-.55*s,.6*s,-.22*s,.55*s);h.bezierCurveTo(-.08*s,.53*s,0,.42*s,0,.3*s);
  h.bezierCurveTo(0,.42*s,.08*s,.53*s,.22*s,.55*s);h.bezierCurveTo(.55*s,.6*s,.75*s,.05*s,0,-.45*s);return h}
export function makeBubble(txt,{w=1.75,h=.72,col='#ff7a1a',em='#ff6410',ts=.2,left=false,dots=false}={}){const g=new T.Group(),bd=new T.Group();
  const geo=new T.ExtrudeGeometry(bubbleShape(w,h,.34),{depth:.16,bevelEnabled:true,bevelThickness:.07,bevelSize:.06,bevelSegments:6,curveSegments:16});geo.translate(0,0,-.08);if(left){geo.rotateY(Math.PI)}
  const m=new T.MeshStandardMaterial({color:col,roughness:.35,emissive:em,emissiveIntensity:.3,envMapIntensity:.15});bd.add(new T.Mesh(geo,m));g.add(bd);let tx=null,dt=[];
  if(dots){for(let i=0;i<3;i++){const d=new T.Mesh(new T.SphereGeometry(.085,24,16),glow('#ffffff',.95));d.position.set((i-1)*.34,0,.18);g.add(d);dt.push(d)}}else{tx=text3(txt,ts,.03,glow('#ffffff',.92),.008);tx.position.set(0,-ts*.36,.17);g.add(tx)}
  g.userData={m,tx,dt};return g}
// soft round particles
export function points(n,gen,size,color,op=1){const p=new Float32Array(n*3),s=new Float32Array(n);for(let i=0;i<n;i++){const v=gen(i);p.set(v,i*3);s[i]=.4+rnd()*1.1}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('s',new T.BufferAttribute(s,1));
  const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{c:{value:new T.Color(color)},sz:{value:size},op:{value:op},off:{value:new T.Vector3()},box:{value:new T.Vector3(1e6,1e6,1e6)},org:{value:new T.Vector3()},st:{value:0}},
   vertexShader:`attribute float s;uniform float sz;uniform vec3 off,box,org;varying float a;void main(){vec3 p=position+off;p=org+mod(p-org+box*.5,box)-box*.5;vec4 v=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float d=-v.z;gl_PointSize=clamp(sz*s*1000./d,1.,70.);a=smoothstep(.25,1.2,d)*smoothstep(26.,6.,d)*min(1.,8./gl_PointSize+.18);}`,
   fragmentShader:`uniform vec3 c;uniform float op;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*op*a*smoothstep(1.,.1,r),1.);}`});
  const o=new T.Points(g,m);o.frustumCulled=false;return o}
// ---------- post: bloom at 1/4, 1/8, 1/16 + ACES + vignette + fxaa-ish ----------
export class Post{
  constructor(r){this.r=r;const h={type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter};
    this.main=new T.WebGLRenderTarget(W,H,{...h,samples:4});this.b=[4,8,16,32].map(d=>[0,1].map(()=>new T.WebGLRenderTarget(Math.ceil(W/d),Math.ceil(H/d),{...h,depthBuffer:false})));
    this.q=new T.Mesh(new T.PlaneGeometry(2,2));this.q.frustumCulled=false;this.s=new T.Scene();this.s.add(this.q);this.c=new T.OrthographicCamera(-1,1,1,-1,0,1);
    const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';const M=(u,f)=>new T.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:'varying vec2 v;'+f,depthTest:false,depthWrite:false,toneMapped:false});
    this.br=M({t:{value:null},p:{value:new T.Vector2(1/W,1/H)},k:{value:1}},`uniform sampler2D t;uniform vec2 p;uniform float k;void main(){vec3 c=vec3(0.);for(int i=0;i<2;i++)for(int j=0;j<2;j++){c+=min(texture2D(t,v+(vec2(i,j)*2.-1.)*p).rgb,vec3(12.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(k*.55,k*1.5,l),1.);}`);
    this.bl=M({t:{value:null},d:{value:new T.Vector2()}},`uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,v).rgb*.1964;c+=(texture2D(t,v+d*1.4117).rgb+texture2D(t,v-d*1.4117).rgb)*.2969;c+=(texture2D(t,v+d*3.2941).rgb+texture2D(t,v-d*3.2941).rgb)*.0945;c+=(texture2D(t,v+d*5.1765).rgb+texture2D(t,v-d*5.1765).rgb)*.0104;gl_FragColor=vec4(c,1.);}`);
    this.fin=M({t:{value:null},b0:{value:null},b1:{value:null},b2:{value:null},b3:{value:null},ex:{value:1},bs:{value:1},vg:{value:.55},ca:{value:.0008},fl:{value:new T.Vector4(0,0,0,0)},sd:{value:0},wb:{value:0},hv:{value:0}},
     `uniform sampler2D t,b0,b1,b2,b3;uniform float ex,bs,vg,ca,sd,wb,hv;uniform vec4 fl;
      vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+sd)*43758.5453);}
      void main(){vec2 d=v-.5;vec2 u=v+wb*vec2(sin(v.y*22.+sd*3.),cos(v.x*17.+sd*2.))*.012;vec2 o=d*dot(d,d)*ca*20.;
      vec3 c=vec3(texture2D(t,u+o).r,texture2D(t,u).g,texture2D(t,u-o).b);
      c+=bs*(texture2D(b0,u).rgb*.55+texture2D(b1,u).rgb*.5+texture2D(b2,u).rgb*.45+texture2D(b3,u).rgb*.4);
      c*=ex;c*=1.-vg*smoothstep(.25,.95,length(d*vec2(1.15,1.)*1.35));c=mix(c,fl.rgb,fl.a);c=pow(aces(c),vec3(1./2.2));
      if(hv>0.){float l=clamp(dot(c,vec3(1.05,.42,-.62))*1.15+.10,0.,1.);vec3 q=l<.25?mix(vec3(.02,.0,.09),vec3(.26,.02,.42),l*4.):l<.5?mix(vec3(.26,.02,.42),vec3(.85,.12,.32),(l-.25)*4.):l<.75?mix(vec3(.85,.12,.32),vec3(1.,.58,.10),(l-.5)*4.):mix(vec3(1.,.58,.10),vec3(1.,1.,.86),(l-.75)*4.);q*=.93+.07*sin(gl_FragCoord.y*1.05);c=mix(c,q,step(v.y,hv));}c+=(h(gl_FragCoord.xy)+h(gl_FragCoord.yx+7.)-1.)/255.;gl_FragColor=vec4(c,1.);}`)}
  pass(m,rt){this.q.material=m;this.r.setRenderTarget(rt);this.r.render(this.s,this.c)}
  render(sc,cam,o={}){const r=this.r;r.setRenderTarget(this.main);r.clear();r.render(sc,cam);
    this.br.uniforms.t.value=this.main.texture;this.br.uniforms.k.value=o.th??1;this.pass(this.br,this.b[0][0]);
    for(let i=0;i<4;i++){const [a,b]=this.b[i];if(i){this.bl.uniforms.t.value=this.b[i-1][0].texture;this.bl.uniforms.d.value.set(0,0);this.pass(this.bl,a)}
      const w=a.width,hh=a.height;this.bl.uniforms.t.value=a.texture;this.bl.uniforms.d.value.set(1/w,0);this.pass(this.bl,b);this.bl.uniforms.t.value=b.texture;this.bl.uniforms.d.value.set(0,1/hh);this.pass(this.bl,a)}
    const u=this.fin.uniforms;u.t.value=this.main.texture;for(let i=0;i<4;i++)u['b'+i].value=this.b[i][0].texture;
    u.ex.value=o.ex??1;u.bs.value=o.bs??1;u.vg.value=o.vg??.55;u.ca.value=o.ca??.0008;u.fl.value.set(...(o.fl||[0,0,0,0]));u.sd.value=(o.t||0)%10;u.wb.value=o.wb||0;u.hv.value=o.hv||0;this.pass(this.fin,null)}
}
