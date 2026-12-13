import * as THREE from 'three';
import {mergeGeometries} from '../node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
const W=720,H=1280;
const R=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
R.setSize(W,H);R.setPixelRatio(1);document.getElementById('gl').appendChild(R.domElement);
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(48,W/H,0.3,900);
let seed=7;const rnd=(a=0,b=1)=>{seed=(seed*16807)%2147483647;return a+(b-a)*(seed/2147483647)};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ease=k=>{k=clamp(k);return k*k*(3-2*k)};
const L=c=>new THREE.MeshLambertMaterial({color:c});
const V=new THREE.MeshLambertMaterial({vertexColors:true});
/* geometry helper: coloured, transformed part */
function part(geo,color,{p=[0,0,0],r=[0,0,0],s=[1,1,1]}={}){
 let g=geo.index?geo.toNonIndexed():geo;g.deleteAttribute('uv');
 const m=new THREE.Matrix4().compose(new THREE.Vector3(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)),new THREE.Vector3(...s));
 g.applyMatrix4(m);const c=new THREE.Color(color),n=g.attributes.position.count,a=new Float32Array(n*3);
 for(let i=0;i<n;i++){a[i*3]=c.r;a[i*3+1]=c.g;a[i*3+2]=c.b}g.setAttribute('color',new THREE.BufferAttribute(a,3));return g;}
const sph=(r,w=14,h=10)=>new THREE.SphereGeometry(r,w,h),cyl=(a,b,h,s=8)=>new THREE.CylinderGeometry(a,b,h,s),cone=(r,h,s=10)=>new THREE.ConeGeometry(r,h,s),box=(a,b,c)=>new THREE.BoxGeometry(a,b,c);
const dummy=new THREE.Object3D();
function inst(geo,mat,n,fn){const m=new THREE.InstancedMesh(geo,mat,n);for(let i=0;i<n;i++){dummy.position.set(0,0,0);dummy.rotation.set(0,0,0);dummy.scale.set(1,1,1);const c=fn(i,dummy);dummy.updateMatrix();m.setMatrixAt(i,dummy.matrix);if(c)m.setColorAt(i,c)}scene.add(m);m.frustumCulled=false;return m;}

/* dawn sky */
{const c=document.createElement('canvas');c.width=4;c.height=256;const g=c.getContext('2d'),gr=g.createLinearGradient(0,0,0,256);
gr.addColorStop(0,'#24365f');gr.addColorStop(.3,'#5d6f9e');gr.addColorStop(.46,'#f0a878');gr.addColorStop(.55,'#ffd9a0');gr.addColorStop(1,'#ffd9a0');g.fillStyle=gr;g.fillRect(0,0,4,256);
const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;scene.background=t;}
scene.fog=new THREE.Fog(0xc9c3d0,130,520);
scene.add(new THREE.HemisphereLight(0xdfe8ff,0x6a6f80,1.45));
const sun=new THREE.DirectionalLight(0xffd2a0,1.7);sun.position.set(-6,7,-5);scene.add(sun);
{const g=new THREE.PlaneGeometry(1400,1400,140,140);g.rotateX(-Math.PI/2);const p=g.attributes.position,col=[],c=new THREE.Color();
for(let i=0;i<p.count;i++){c.setHSL(.6,.25,.74+rnd(-.035,.035));col.push(c.r,c.g,c.b)}g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));scene.add(new THREE.Mesh(g,V));}
inst(new THREE.ConeGeometry(.05,.35,3).translate(0,.14,0),L(0x8c8a6e),2500,(i,d)=>{d.position.set(rnd(-28,28),0,rnd(-30,14));d.rotation.z=rnd(-.4,.4);d.scale.setScalar(rnd(.5,1.2))});
inst(new THREE.DodecahedronGeometry(1),new THREE.MeshLambertMaterial({color:0x747c8c,flatShading:true}),110,(i,d)=>{let x,z;do{x=rnd(-40,40);z=rnd(-25,20)}while(Math.abs(x)<6&&Math.abs(z)<9);d.position.set(x,0,z);d.rotation.set(rnd(0,3),rnd(0,3),0);const s=rnd(.15,.8);d.scale.set(s,s*.7,s)});
{const pine=mergeGeometries([part(cyl(.25,.3,1.4),0x4d3322,{p:[0,.7,0]}),part(cone(1.5,2.2,7),0x1d4a44,{p:[0,2.1,0]}),part(cone(1.0,.9,7),0xeef2fb,{p:[0,2.8,0]}),part(cone(1.2,1.9,7),0x215249,{p:[0,3.2,0]}),part(cone(.8,1.6,7),0x255a50,{p:[0,4.1,0]}),part(cone(.45,.8,7),0xf4f7ff,{p:[0,4.55,0]})]);
 const forest=(n,fn)=>inst(pine,V,n,(i,d)=>{const[x,z,s]=fn(i);d.position.set(x,0,z);d.rotation.y=rnd(0,6);d.scale.setScalar(s)});
 forest(260,()=>[rnd(-60,60),rnd(20,55),rnd(.9,1.8)]);forest(110,i=>[(i%2?1:-1)*rnd(21,55),rnd(-16,22),rnd(.9,1.6)]);forest(900,()=>[rnd(-270,270),rnd(-345,-300),rnd(1.5,3)]);}
/* snowy ridges */
for(const [z,hh,ph] of [[-480,135,0],[-435,80,2.3]]){const g=new THREE.PlaneGeometry(1500,1,170,10),p=g.attributes.position,col=[],c=new THREE.Color();
 for(let i=0;i<p.count;i++){const x=p.getX(i),k=p.getY(i)+.5,h=hh*(.6+.26*Math.sin(x*.017+ph)+.16*Math.sin(x*.043+ph*2)+.07*Math.sin(x*.13));p.setXYZ(i,x,k*h-3,-(k*k)*30);c.set(k>.68+.08*Math.sin(x*.21)?0xf6f3fa:(ph?0x56617f:0x7b829f));col.push(c.r,c.g,c.b)}
 g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.computeVertexNormals();const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,fog:false}));m.position.z=z;scene.add(m);}
/* falling snow */
const SN=900,snowG=new THREE.BufferGeometry(),snowB=[];for(let i=0;i<SN;i++)snowB.push([rnd(-30,30),rnd(0,20),rnd(-45,20),rnd(0,6)]);
snowG.setAttribute('position',new THREE.BufferAttribute(new Float32Array(SN*3),3));
const snow=new THREE.Points(snowG,new THREE.PointsMaterial({color:0xffffff,size:.09}));snow.frustumCulled=false;scene.add(snow);
function snowAt(t){const p=snowG.attributes.position;snowB.forEach((b,i)=>p.setXYZ(i,b[0]+Math.sin(t+b[3])*.4,((b[1]-t*1.6)%20+20)%20,b[2]));p.needsUpdate=true;}
/* shadows */
const shTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),gr=g.createRadialGradient(32,32,4,32,32,31);gr.addColorStop(0,'rgba(20,30,70,.45)');gr.addColorStop(1,'rgba(20,30,70,0)');g.fillStyle=gr;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
const shMat=new THREE.MeshBasicMaterial({map:shTex,transparent:true,depthWrite:false}),shGeo=new THREE.PlaneGeometry(2,2).rotateX(-Math.PI/2);
/* soldier (faces +z) */
const OL=0x2b6cb0,OD=0x24324f,SK=0xe8b88f,BT=0x2a2018;
function soldier(){const g=new THREE.Group(),body=new THREE.Group();g.add(body);
 const parts=[part(cyl(.42,.46,.85,14),OL,{p:[0,1.12,0]}),part(cyl(.47,.47,.13,14),BT,{p:[0,.76,0]}),part(sph(.42,16,12),OL,{p:[0,1.5,0],s:[1.02,.6,.95]}),
  part(sph(.46,22,18),SK,{p:[0,2.03,.02]}),part(sph(.49,22,14),0x2a1a10,{p:[0,2.2,-.07],s:[1,.86,1]}),
  part(box(.24,.2,.09),OD,{p:[-.18,1.08,.44]}),part(box(.24,.2,.09),OD,{p:[.18,1.08,.44]}),part(box(.55,.62,.25),OD,{p:[0,1.2,-.52]})];
 for(const [x,y,z,r] of [[-.2,1.35,.38,.14],[.24,1.0,.36,.12],[.1,1.5,.33,.1],[-.3,.95,.3,.11],[.34,1.32,.27,.1]])if(0)parts.push(part(sph(r,8,6),0x6f7f48,{p:[x,y,z],s:[1,.7,.35]}));
 body.add(new THREE.Mesh(mergeGeometries(parts),V));
 const f=[];for(const s of [-1,1])f.push(part(sph(.065,10,8),0x1a100a,{p:[s*.16,2.02,.45],s:[1,1.2,.6]}),part(sph(.02,6,5),0xffffff,{p:[s*.16+.02,2.05,.49]}),part(box(.17,.04,.04),0x3a241a,{p:[s*.16,2.13,.46],r:[0,0,-s*.18]}));
 f.push(part(sph(.06,8,6),0xd9a57c,{p:[0,1.92,.47]}),part(box(.17,.035,.03),0x8a4a3a,{p:[0,1.79,.455]}));
 body.add(new THREE.Mesh(mergeGeometries(f),new THREE.MeshBasicMaterial({vertexColors:true})));
 const wings=[];for(const s of [-1,1]){const w=new THREE.Group();w.position.set(s*.5,1.5,0);w.add(new THREE.Mesh(mergeGeometries([part(cyl(.13,.11,.72,9),OL,{p:[s*.05,-.32,0],r:[0,0,s*.14]}),part(sph(.12,10,8),SK,{p:[s*.1,-.72,0]})]),V));body.add(w);wings.push(w)}
 const legs=[];for(const s of [-1,1]){const l=new THREE.Mesh(mergeGeometries([part(cyl(.17,.14,.55,9),OD,{p:[0,-.27,0]}),part(box(.28,.22,.4),BT,{p:[0,-.61,.06]})]),V);l.position.set(s*.2,.72,0);g.add(l);legs.push(l)}
 const sh=new THREE.Mesh(shGeo,shMat);sh.position.y=.04;g.add(sh);g.userData={body,wings,legs};scene.add(g);return g;}
const hero=soldier();
const friends=[];for(let i=0;i<16;i++){const f=soldier();f.scale.setScalar(.9);friends.push(f)}
function pose(ch,t,{hop=0,walk=0,flap=0,ph=0}={}){const u=ch.userData;u.body.position.set(0,Math.sin(t*3+ph)*.018+Math.abs(Math.sin(t*9+ph))*walk*.07,0);u.body.rotation.y=Math.sin(t*1.1+ph)*.05;
 u.wings[0].rotation.z=-flap*2.3;u.wings[1].rotation.z=flap*2.3;u.wings.forEach((w,i)=>w.rotation.x=walk*Math.sin(t*11+ph+i*3.14)*.6);u.legs.forEach((l,i)=>l.rotation.x=-walk*Math.sin(t*11+ph+i*3.14)*.7);ch.position.y=hop;}

friends.forEach(f=>f.visible=false);
/* the debt wall */
const wall=new THREE.Group(),blocks=[];{const st=new THREE.MeshLambertMaterial({color:0x8a2a2f,flatShading:true});
 for(let r=0;r<6;r++)for(let c=0;c<6;c++){const m=new THREE.Mesh(new THREE.BoxGeometry(.98,.7,.8),st);const x=(c-2.5)*1.02+(r%2?.25:-.25),y=.36+r*.73;m.position.set(x,y,0);wall.add(m);blocks.push({m,x,y,vx:x*rnd(1.2,2.4)+rnd(-1,1),vy:rnd(2,8),vz:rnd(-5,3),rx:rnd(-6,6),rz:rnd(-6,6)})}
 const c=document.createElement('canvas');c.width=900;c.height=420;const g=c.getContext('2d');g.fillStyle='#14090b';g.fillRect(0,0,900,420);g.strokeStyle='#ff5560';g.lineWidth=22;g.strokeRect(16,16,868,388);g.textAlign='center';g.fillStyle='#fff';g.font='900 110px Montserrat';g.fillText("OKAN'A BORÇ",450,160);g.fillStyle='#ff5560';g.font='900 150px Montserrat';g.fillText('500.000 TL',450,340);
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const sign=new THREE.Mesh(new THREE.PlaneGeometry(4.6,2.15),new THREE.MeshBasicMaterial({map:t,fog:false}));sign.position.set(0,3.75,-.45);sign.rotation.y=Math.PI;wall.add(sign);wall.userData.sign=sign;}
wall.position.set(0,0,2.6);scene.add(wall);
/* golden coins rain */
const coins=new THREE.InstancedMesh(new THREE.CylinderGeometry(.2,.2,.05,16),new THREE.MeshLambertMaterial({color:0xffc83d,emissive:0x6a4600}),160);coins.frustumCulled=false;scene.add(coins);
const cb=[];for(let i=0;i<160;i++)cb.push([rnd(-4.5,4.5),rnd(0,10),rnd(-4,3),rnd(0,6),rnd(2.5,4.5)]);
/* captions */
const WORDS=window.WORDS,K=window.K,D=window.D,up=s=>s.toLocaleUpperCase('tr-TR');
const chunks=[];{let c=[];for(const w of WORDS){c.push(w);if(/[.,!?:]$/.test(w[0])||c.length>=3||c.map(x=>x[0]).join(' ').length>=14){chunks.push(c);c=[]}}if(c.length)chunks.push(c)}
const HI=/\d|Mehmet|borc|Borc|kazand|kaybett|Kasa|hisse|Sence|Takip|biyoda|yaz/;
const $=id=>document.getElementById(id);
function caption(t){let c=null;for(let i=0;i<chunks.length;i++){const n=chunks[i+1]?chunks[i+1][0][1]:999;if(t>=chunks[i][0][1]-.03&&t<n-.03){c=chunks[i];break}}
 const e=$('cap');if(!c){e.innerHTML='';return}e.innerHTML=c.map(w=>`<span class="${HI.test(w[0])?'y':''}" style="opacity:${t>=w[1]-.03?1:.35}">${up(w[0])}</span>`).join(' ');e.style.transform=`scale(${.9+.1*Math.min(1,Math.max(0,(t-c[0][1])/.12))})`}
const show=(id,on,a=0,t=0)=>{const el=$(id);if(!el)return;el.style.display=on?'':'none';if(on){const k=clamp((t-a)/.22);el.style.scale=String(1+Math.sin(k*3.14)*.12-(1-k)*.35);el.style.opacity=String(clamp(k*2))}};
const P=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
function look(p,at,fov=46){cam.position.set(...p);cam.fov=fov;cam.updateProjectionMatrix();cam.lookAt(...at);cam.updateMatrixWorld()}
window.renderAt=function(t){
 blocks.forEach(b=>{b.m.position.set(b.x,b.y,0);b.m.rotation.set(0,0,0)});
 const rain=D.won&&t<K.pick;
 for(let i=0;i<160;i++){const c=cb[i];if(rain){dummy.position.set(c[0],((c[1]-t*c[4])%10+10)%10,c[2]*.3+1.2);dummy.rotation.set(t*c[3],t*2+c[3],0);dummy.scale.setScalar(.55)}else dummy.position.set(0,-9,0);dummy.updateMatrix();dummy.scale.setScalar(1);coins.setMatrixAt(i,dummy.matrix)}coins.instanceMatrix.needsUpdate=true;
 wall.userData.sign.visible=false;snowAt(t);hero.position.set(0,0,0);hero.rotation.y=Math.PI;pose(hero,t,{flap:(D.won&&t<K.pick)||t>=K.ask?1:0});hero.userData.body.rotation.x=(!D.won&&D.has&&t<K.pick)?.14:0;
 if(t<K.pick){const k=ease(t/K.pick);look(P([-1.6,3,-9],[0,2.7,-10.5],k),[0,2.3,1],46)}
 else if(t<K.ask){const k=ease((t-K.pick)/(K.ask-K.pick));look(P([2.6,2.4,-7],[1.2,3.4,-10],k),[0,2.7,0],46)}
 else{const k=ease((t-K.ask)/6);look(P([0,3,-10],[1,5,-13],k),[0,2.5,1],46)}
 caption(t);
 show('a1',t<K.pick,.05,t);show('a2',t>=K.kasa&&t<K.pick,K.kasa,t);
 show('p1',t>=K.pick&&t<K.ask,K.pick,t);show('p2',t>=K.price&&t<K.ask,K.price,t);
 show('ask',t>=K.ask,K.ask,t);
 R.render(scene,cam);
};
window.ready=true;
