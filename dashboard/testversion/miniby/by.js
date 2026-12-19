// Mini-byen: 3D-overblik i Tycoon-stil. Data kommer fra hoved-scriptet via window.BYB; modulet tegner og reagerer.
(async()=>{
const B=window.BYB,$=s=>document.querySelector(s);
const card=$('#bycard'),wrap=$('#bywrap'),LAB=$('#bylabels');
const RM=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
const W0=innerWidth,coarse=matchMedia('(pointer:coarse)').matches;
const tier=W0<760?'phone':(W0<=1366||coarse)?'ipad':'pc';
const shadows=tier!=='phone';
let T,GLTFLoader,OrbitControls,SU,renderer;
function fallback(why){console.warn('Mini-byen utilgængelig:',why);document.body.classList.add('nocity');card.hidden=true;
 const o=$('.card.org'),a=$('#composer');if(o&&a)a.parentNode.insertBefore(o,a);window.BY={update(){},dbg:()=>({fallback:true})}}
try{
 T=await import('three');({GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js'));({OrbitControls}=await import('three/addons/controls/OrbitControls.js'));SU=await import('three/addons/utils/SkeletonUtils.js');
 renderer=new T.WebGLRenderer({antialias:tier!=='phone',powerPreference:'low-power'});
}catch(e){return fallback(e)}
const cv=renderer.domElement;cv.id='bycv';cv.setAttribute('aria-hidden','true');wrap.prepend(cv);
renderer.setPixelRatio(tier==='phone'?1:Math.min(devicePixelRatio||1,2));renderer.outputColorSpace=T.SRGBColorSpace;
if(shadows){renderer.shadowMap.enabled=true;renderer.shadowMap.type=tier==='pc'?T.PCFSoftShadowMap:T.PCFShadowMap}
const scene=new T.Scene(),cam=new T.PerspectiveCamera(32,1,1,500);
const hemi=new T.HemisphereLight(0xffffff,0x8a9a8a,1.4),sunL=new T.DirectionalLight(0xffffff,2.4);
scene.add(hemi,sunL,sunL.target);
if(shadows){sunL.castShadow=true;const s=sunL.shadow;s.mapSize.set(tier==='pc'?2048:1024,tier==='pc'?2048:1024);const c=s.camera;c.left=-48;c.right=48;c.top=48;c.bottom=-48;c.near=10;c.far=140;s.bias=-.0006;s.normalBias=.06}
scene.fog=new T.Fog(0xbfe6ff,140,300);
const controls=new OrbitControls(cam,cv);
Object.assign(controls,{enablePan:false,enableDamping:true,dampingFactor:.12,minPolarAngle:.45,maxPolarAngle:1.15,minAzimuthAngle:-1.1,maxAzimuthAngle:1.1,minDistance:14,rotateSpeed:.6,zoomSpeed:.8});
const mono=(a,b)=>a.set(b[0],b[1],b[2]);
/* ---------- indlæsning ---------- */
const SRC={huse:['/_blob/cd21b242287d0cbb1d31c6bc85e35266',1624876],moebler:['/_blob/05efd9c8e063e01ffc892562b69164ad',795092],figurer:['/_blob/238986781baed417880df3f57484e1e7',441512],kharvox:['/_blob/b7db325e8893427be7a2436a34cc819a',690644]};
const prog={},ldr=$('#byload');
const showP=()=>{const t=Object.values(SRC).reduce((s,x)=>s+x[1],0),l=Object.keys(SRC).reduce((s,k)=>s+Math.min(prog[k]||0,SRC[k][1]),0);ldr.textContent='Bygger byen… '+Math.round(l/t*100)+' %'};
const G={};
try{await Promise.all(Object.keys(SRC).map(k=>new Promise((res,rej)=>new GLTFLoader().load(SRC[k][0],g=>{G[k]=g;prog[k]=SRC[k][1];showP();res()},e=>{prog[k]=e.loaded;showP()},rej))))}
catch(e){return fallback(e)}
ldr.hidden=true;
const HUSE=G.huse.scene,MOB=G.moebler.scene;
/* ---------- materialer der skifter med døgnet ---------- */
const lysM=[],glasM=[],skM=[];
for(const root of[HUSE,MOB])root.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){if(m.name==='lys'&&!lysM.includes(m))lysM.push(m);if(m.name==='glas'&&!glasM.includes(m))glasM.push(m);if(m.name==='skaerm'&&root===HUSE&&!skM.includes(m))skM.push(m)}});
/* ---------- grund + faste ting ---------- */
const V=(x,y,z)=>new T.Vector3(x,y,z),UP=V(0,1,0);
const furn=n=>{const o=MOB.getObjectByName(n).clone(true);o.position.set(0,0,0);o.rotation.set(0,0,0);o.scale.set(1,1,1);shad(o);return o};
function shad(o,recv=true){if(!shadows)return o;o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=recv}});return o}
const ground=new T.Mesh(new T.PlaneGeometry(600,600),new T.MeshLambertMaterial({color:0x8ee06c}));ground.rotation.x=-Math.PI/2;ground.position.y=-.02;ground.receiveShadow=shadows;scene.add(ground);
const fixed=new T.Group();scene.add(fixed);
{const t=furn('torv');fixed.add(t);const f=furn('fontaene');f.position.y=.1;fixed.add(f);
 for(const[x,z,r]of[[-3,-4.6,0],[3,-4.6,0],[-3,4.8,Math.PI],[3,4.8,Math.PI]]){const b=furn('baenk');b.position.set(x,.08,z);b.rotation.y=r;fixed.add(b)}
 for(const[x,z]of[[-4.4,-4.4],[4.4,-4.4],[-4.4,4.4],[4.4,4.4],[0,-8.6]]){const l=furn('gadelampe');l.position.set(x,0,z);fixed.add(l)}
 for(const[x,z,r]of[[-8.5,-3.5,0],[-8.5,3.8,0],[8.5,-3.6,1],[8.8,3.8,1]]){const t=furn('trae_blomst');t.position.set(x,0,z);t.rotation.y=r;t.scale.setScalar(.95);fixed.add(t)}}
const dyn=new T.Group();scene.add(dyn);
/* ---------- layout ---------- */
const BASE={hus_boss:[0,-14.5],hus_L:[-14,-8.5],hus_taarn:[14,-8.5],hus_glas:[-16.5,3],hus_terrasse:[16.5,3.5],hus_lab:[-9.5,14],vagttaarn:[9,13]};
const MACH={hus_boss:[3.1,2.0,0],hus_L:[3.3,-2.55,Math.PI],hus_taarn:[3.0,2.15,Math.PI],hus_glas:[3.4,-2.6,Math.PI],hus_terrasse:[3.3,-2,Math.PI],hus_lab:[2,-2.7,0],vagttaarn:[.6,-2.1,Math.PI]};
const MODELS=['hus_L','hus_taarn','hus_glas','hus_terrasse'];
const XS=[[-31,-20],[31,-20],[-34,-3],[34,-2],[-30,17],[30,16],[0,-31],[-20,29],[20,28],[-42,10],[42,10],[-40,-24],[40,-24]];
const extraSlot=k=>{if(k<XS.length)return XS[k];const j=k-XS.length,ring=Math.floor(j/10),a=(j%10)*Math.PI/5+ring*.3,r=52+ring*14;return[Math.sin(a)*r*1.1,-Math.cos(a)*r*.85]};
const hue=s=>{let h=0;for(const c of String(s))h=(h*31+c.charCodeAt(0))%360;return h};
let houses=[],hKey='',cityR=30,trees=[];
function structure(){
 const S=B.S,known=new Set(S.cos.map(c=>c.id));
 const cos=[...S.cos].filter(c=>c.id!=='boss').sort((a,b)=>(a.raekkefoelge??99)-(b.raekkefoelge??99)||String(a.navn).localeCompare(b.navn,'da'));
 const byN=(a,b)=>String(a.navn).localeCompare(b.navn,'da');
 const staff=S.ags.filter(a=>a.virksomhed==='boss'&&a.id!=='agent-boss').sort(byN);
 const bossA=S.ags.find(a=>a.id==='agent-boss')||{id:'agent-boss',navn:'Agent Boss'};
 const loose=S.ags.filter(a=>a.id!=='agent-boss'&&(!a.virksomhed||(a.virksomhed!=='boss'&&!known.has(a.virksomhed)))).sort(byN);
 const L=[{id:'boss',kind:'boss',src:'hus_boss',name:'Agent Boss',agents:[bossA,...loose],open:()=>B.openCompany('boss')},
  {id:'lab',kind:'staff',src:'hus_lab',name:'Sandkasse Mode',agents:staff.filter(a=>/sandkasse/i.test(a.id+a.navn)),open(){const a=this.agents[0];a?B.openAgent(a.id):B.toast('Sandkassen har ingen agent endnu')}},
  {id:'vagt',kind:'staff',src:'vagttaarn',name:'Overvågning',agents:staff.filter(a=>!/sandkasse/i.test(a.id+a.navn)),open(){const a=this.agents[0];a?B.openAgent(a.id):B.toast('Overvågning har ingen agent endnu')}}];
 cos.forEach((c,i)=>{const ags=S.ags.filter(a=>a.virksomhed===c.id).sort(byN);L.push({id:c.id,kind:ags.length?'co':'build',src:MODELS[i%4],name:c.navn||c.id,co:c,agents:ags,slot:i<4?BASE[MODELS[i]]:extraSlot(i-4),open:()=>B.openCompany(c.id)})});
 for(const h of L)if(!h.slot)h.slot=BASE[h.src];
 return L}
const FEAT={'ai-radar':'parabol','vielsesguiden':'kapel','jobsoegning':'opslagtavle','ai-handel':'kassestabel','money-maker':'kassestabel','garmin':'plante_stor'};
const featOf=h=>{if(h.kind!=='co')return null;const k=String(h.id+' '+h.name).toLowerCase();for(const[p,n]of Object.entries(FEAT))if(k.includes(p.replace('-',' '))||k.includes(p))return n;if(/radar/.test(k))return'parabol';if(/vielse/.test(k))return'kapel';if(/job/.test(k))return'opslagtavle';if(/handel|money|kasse/.test(k))return'kassestabel';if(/garmin/.test(k))return'plante_stor';return null};
const faceTo=(x,z)=>Math.atan2(-x,-z);
function addRoad(a,b){const d=b.clone().sub(a),L=d.length();if(L<.5)return;d.normalize();const n=Math.ceil(L/4),phi=Math.atan2(-d.x,-d.z);
 for(let i=0;i<n;i++){const r=furn('vej');r.position.copy(a).addScaledVector(d,2+4*i);r.position.y=.0006*(dyn.children.length%80);r.rotation.y=phi;dyn.add(r)}}
function buildCity(){
 dyn.traverse(o=>{if(o.userData.own&&o.material)[].concat(o.material).forEach(m=>m.dispose())});
 dyn.clear();const L=structure();houses=L;
 cityR=Math.max(...L.map(h=>Math.hypot(h.slot[0],h.slot[1])))+14;
 const mk=(src)=>HUSE.getObjectByName(src).clone(true);
 for(const h of L){
  const[x,z]=h.slot,f=faceTo(x,z);h.cen=V(x,0,z);h.face=f;h.walls=[];h.pads=[];h.fwd=V(Math.sin(f),0,Math.cos(f));h.right=V(Math.cos(f),0,-Math.sin(f));
  if(h.kind==='build'){const g=new T.Group();g.position.set(x,0,z);g.rotation.y=f;const hg=furn('byggehegn');hg.position.set(-2,0,0);g.add(hg);const k=furn('kran');k.position.set(3,0,-3);k.rotation.y=2.2;g.add(k);dyn.add(g);h.root=g;g.userData.house=h;
   h.doorOut=h.cen.clone().addScaledVector(h.fwd,4.5);h.tavle=null;h.seatsFree=true;addRoad(h.cen.clone().normalize().multiplyScalar(4.2),h.doorOut);continue}
  const r=mk(h.src);r.position.set(x,0,z);r.rotation.set(0,f,0);r.scale.set(1,1,1);dyn.add(r);r.updateMatrixWorld(true);h.root=r;r.userData.house=h;
  r.traverse(o=>{if(o.isMesh){o.castShadow=shadows;o.receiveShadow=shadows}
   if(/_vaeg_/.test(o.name)){const ms=[];o.traverse(m=>{if(m.isMesh)ms.push(m)});if(o.isMesh)ms.push(o);for(const m of new Set(ms)){m.material=m.material.clone();m.material.transparent=true;m.userData.own=true;m.userData.op=1;m.castShadow=false;h.walls.push(m)}}});
  const nm=n=>{let f=null;r.traverse(o=>{if(!f&&new RegExp('^'+n+'(_\\d+)?$').test(o.name))f=o});return f};
  const wp=n=>{const o=nm(n);if(!o)return null;return{p:o.getWorldPosition(V(0,0,0)),q:o.getWorldQuaternion(new T.Quaternion())}};
  for(let i=0;i<9;i++){const p=wp('plads_'+i);if(!p)break;h.pads.push(p)}
  h.sofa=wp('sofa_plads');h.kaffe=wp('kaffe_plads');h.door=wp('doer');h.tavle=wp('tavle');h.floor=h.kaffe.p.y;
  h.doorOut=h.door.p.clone().addScaledVector(h.fwd,1.6);h.doorOut.y=0;
  const m=MACH[h.src];if(m){h.mach=r.localToWorld(V(m[0],0,-m[1]));h.mach.y=h.floor;const mm=furn('kaffemaskine');mm.position.copy(h.mach);mm.rotation.y=f+m[2];dyn.add(mm);
   const d=h.mach.clone().sub(h.kaffe.p);h.kaffeYaw=Math.atan2(d.x,d.z)}
  const sf=furn('sofa');sf.position.copy(h.sofa.p);sf.quaternion.copy(h.sofa.q);dyn.add(sf);
  h.screens=[];h.pads.forEach((p,i)=>{const fw=V(0,0,1).applyQuaternion(p.q);
   const ch=furn('kontorstol');ch.position.copy(p.p);ch.quaternion.copy(p.q);dyn.add(ch);
   const dk=furn('skrivebord');dk.position.copy(p.p).addScaledVector(fw,.6);dk.quaternion.copy(p.q);dyn.add(dk);
   const pc=furn('computer');pc.position.copy(dk.position);pc.position.y+=.55;pc.quaternion.copy(p.q);
   pc.traverse(o=>{if(o.isMesh&&o.material.name==='skaerm'){o.material=o.material.clone();o.userData.own=true;h.screens[i]=o.material}});dyn.add(pc)});
  const pl=furn('plante_stor');pl.position.copy(h.door.p).addScaledVector(h.right,-1.2).addScaledVector(h.fwd,-.8);pl.scale.setScalar(.8);dyn.add(pl);
  addRoad(h.cen.clone().normalize().multiplyScalar(4.2),h.doorOut);
  const lp=furn('gadelampe');lp.position.copy(h.doorOut).addScaledVector(h.right,2.2);dyn.add(lp);
 }
 for(const h of L){const fn=featOf(h);if(!fn||h.kind==='boss')continue;
  const f=furn(fn);const base=h.doorOut.clone().addScaledVector(h.right,fn==='kapel'?-7:4).addScaledVector(h.fwd,fn==='kapel'?-2:1.4);base.y=0;f.position.copy(base);f.rotation.y=h.face+(fn==='kapel'?0:0);dyn.add(f);h.feat=f;
  if(fn==='kapel'){const b=furn('blomsterbue');b.position.copy(h.doorOut).addScaledVector(h.fwd,1.2);b.rotation.y=h.face;dyn.add(b)}}
 // træer og snepletter: ikke tæt på huse/torv
 const rnd=(()=>{let s=7;return()=>(s=(s*16807)%2147483647)/2147483647})(),want=tier==='phone'?18:40;let n=0,tries=0;trees=[];
 while(n<want&&tries++<400){const R=cityR+8,x=(rnd()*2-1)*R*1.25,z=(rnd()*2-1)*R*.9;
  if(Math.hypot(x,z)<9||L.some(h=>Math.hypot(x-h.slot[0],z-h.slot[1])<12.5)||trees.some(t=>Math.hypot(x-t[0],z-t[1])<4.5))continue;
  const t=furn(rnd()<.8?'trae':'trae_blomst');t.position.set(x,0,z);t.rotation.y=rnd()*6;t.scale.setScalar(.9+rnd()*.7);dyn.add(t);trees.push([x,z]);n++}
 if(tier!=='phone')for(const[x,z]of[[-18,-26],[14,-25],[-26,20],[30,24]]){if(L.some(h=>Math.hypot(x-h.slot[0],z-h.slot[1])<12))continue;const s=furn('sneplet');s.position.set(x,0,z);s.rotation.y=x;dyn.add(s)}
 applyTime();fit();buildLabels();
 for(const F of Object.values(figs))seat(F);
}
/* ---------- tid på dagen ---------- */
let sun=1;
const sunF=h=>h<5.5||h>21?0:h>=8&&h<=18?1:h<8?(h-5.5)/2.5:1-(h-18)/3;
const cDay=new T.Color(0xbfe6ff),cNight=new T.Color(0x0c1433),cDusk=new T.Color(0xffb184),sky=new T.Color();
function applyTime(){const d=new Date(),h=d.getHours()+d.getMinutes()/60;sun=sunF(h);
 sky.copy(cNight).lerp(cDay,sun);if(sun>.04&&sun<.7)sky.lerp(cDusk,(1-Math.abs(sun-.3)/.4)*.45);
 scene.background=sky;scene.fog.color.copy(sky);
 hemi.intensity=.95+.6*sun;hemi.color.set(0x9fb4ff).lerp(new T.Color(0xffffff),sun);
 sunL.color.set(0x93a8ff).lerp(new T.Color(0xfff1d6),sun);sunL.intensity=.9+1.5*sun;
 const e=.45+.55*Math.max(sun,.3);sunL.position.set(30*(h<12?-1:1)*.6,60*e,24);sunL.target.position.set(0,0,0);
 const night=sun<.5;
 lysM.forEach(m=>{m.emissive.set(0xffe6a0);m.emissiveIntensity=night?4:.15});
 glasM.forEach(m=>{m.emissive.set(0xffd27a);m.emissiveIntensity=night?(1-sun)*1.8:0});
 skM.forEach(m=>{m.emissive.set(0x7fd8ff);m.emissiveIntensity=night?1.6:.5});
 wrap.classList.toggle('night',night);return sun}
setInterval(applyTime,30000);
/* ---------- figurer ---------- */
const PALS=[['#ffcf9f','#e5484d','#6b3f26'],['#c98f5e','#2fb6b0','#1c1c1c'],['#ffd9b8','#ffd23f','#d9742b'],['#8d5a3a','#9d6be0','#222222'],['#f3c29a','#4a90e2','#b5432a'],['#e0a878','#7ed957','#3b2a1a'],['#ffcf9f','#ff8fb8','#f2c14e'],['#b97a57','#ff9a3c','#2a2a35']];
const figs={},proxies=[];
const Y=V(0,1,0);
function mkFig(id,isK,seed){
 const g0=isK?G.kharvox:G.figurer,root=SU.clone(g0.scene),pal=PALS[hue(seed||id)%8];
 const F={id,isK,g:new T.Group(),root,acts:{},face:{},fv:{glad:0,koncentreret:0,sur:0,sover:0},mode:'',q:null,pop:null,lab:null,path:null,t:0};
 root.traverse(o=>{if(!(o.isMesh||o.isSkinnedMesh))return;o.frustumCulled=false;o.castShadow=shadows;
  if(!isK&&o.material&&['toej','haar','hud'].includes(o.material.name)){o.material=o.material.clone();o.material.color.set(pal[{hud:0,toej:1,haar:2}[o.material.name]]);o.userData.own=true}
  if(o.morphTargetDictionary&&/^hoved_mesh/.test(o.name))(F.heads=F.heads||[]).push(o)});
 root.traverse(o=>{if(o.name==='kuvert')F.kuv=o;if(o.name==='kop')F.kop=o});
 if(F.kuv)F.kuv.visible=false;if(F.kop)F.kop.visible=false;
 F.g.add(root);F.mix=new T.AnimationMixer(root);for(const c of g0.animations)F.acts[c.name]=F.mix.clipAction(c);
 const hit=new T.Mesh(new T.CylinderGeometry(.55,.55,1.5,8),new T.MeshBasicMaterial({visible:false}));hit.position.y=.75;hit.userData.fig=F;F.g.add(hit);proxies.push(hit);F.hit=hit;
 dyn.parent.add(F.g);return F}
function play(F,n,o={}){const a=F.acts[n];if(!a)return;if(F.cur===a&&!o.force)return;
 a.reset();a.setLoop(o.once?T.LoopOnce:T.LoopRepeat,Infinity);a.clampWhenFinished=!!o.once;a.enabled=true;a.setEffectiveWeight(1);a.setEffectiveTimeScale(o.speed||1);
 if(F.cur&&F.cur!==a&&!RM())a.crossFadeFrom(F.cur,o.fade??.25,false);a.play();F.cur=a;F.clip=n;
 if(F.kuv)F.kuv.visible=n==='bær_kuvert'||!!F.keepKuv;if(F.kop)F.kop.visible=n==='drik_kaffe';
 if(RM()){a.time=a.getClip().duration*.3;F.mix.timeScale=1;F.mix.update(0);F.mix.timeScale=0}}
const faceSet=(F,k)=>{F.face=k?{[k]:1}:{}};
function placeAt(F,p,yaw,sit){F.g.position.copy(p);F.g.quaternion.setFromAxisAngle(Y,yaw)}
function seat(F){ // går tilbage til plads og viser status
 const h=F.house;F.q=null;F.path=null;F.busy=false;F.g.scale.setScalar(1);
 if(!h||h.kind==='build'){outside(F);return}
 const st=F.st;
 if(st==='sov'&&h.sofa){F.g.position.copy(h.sofa.p);F.g.position.y+=.3;F.g.quaternion.copy(h.sofa.q);play(F,'sov');faceSet(F,'sover');F.mode='sleep';return}
 const p=h.pads[F.padI];
 if(!p){outside(F);return}
 F.g.position.copy(p.p);F.g.quaternion.copy(p.q);F.mode='seat';
 if(st==='fejl'){play(F,'hoved_i_haender');faceSet(F,'sur')}
 else if(st==='arbejder'){play(F,'sid_tast');faceSet(F,'koncentreret')}
 else if(st==='klar'){play(F,'sid_idle');faceSet(F,'glad');F.next=performance.now()+4000+Math.random()*9000}
 else{play(F,'sid_idle');faceSet(F,null)}}
function outside(F){const h=F.house;if(!h)return;const k=F.padI-(h.pads.length||0);F.mode='out';
 F.g.position.copy(h.doorOut).addScaledVector(h.right,2.2+1.1*Math.max(0,k));F.g.position.y=0;F.g.quaternion.setFromAxisAngle(Y,h.face);
 if(F.st==='sov'){play(F,'sov');faceSet(F,'sover');F.g.position.y=.1}else if(F.st==='arbejder'){play(F,'idle');faceSet(F,'koncentreret')}else if(F.st==='fejl'){play(F,'idle');faceSet(F,'sur')}else{play(F,'vink');faceSet(F,'glad')}}
function popTo(F,fn){if(RM()){fn();return}F.pop={ph:0,t:0,fn}}
function clearPath(h,a,b){if(!h||!h.walls.length)return true;const d=b.clone().sub(a),L=d.length();RC.set(a.clone().setY(a.y+.5),d.normalize());RC.far=L;RC.near=0;return RC.intersectObjects(h.walls,false).length===0}
const RC=new T.Raycaster();
function coffeeTrip(F){const h=F.house,p=h.pads[F.padI];if(!p||!h.kaffe||RM()||F.busy)return;
 const stand=p.p.clone().add(V(.75,0,0).applyQuaternion(p.q)),kp=h.kaffe.p.clone();
 if(!clearPath(h,stand,kp)||!clearPath(h,p.p.clone(),stand))return;F.busy=true;
 F.q=[{fn:()=>{F.g.position.copy(stand);F.mode='stand'}},{walk:[kp],clip:'gaa'},{do:'drik_kaffe',t:4.2,yaw:h.kaffeYaw},{walk:[stand],clip:'gaa'},{fn:()=>seat(F)}]}
function enq(F,steps){F.busy=true;F.q=steps}
function runQ(F,dt){
 if(F.pop){const p=F.pop;p.t+=dt;const k=Math.min(1,p.t/.22);F.g.scale.setScalar(Math.max(.001,p.ph===0?1-k:k));if(k>=1){if(p.ph===0){p.fn();p.ph=1;p.t=0}else{F.pop=null;F.g.scale.setScalar(1)}}return true}
 if(F.path){const tgt=F.path[0],d=tgt.clone().sub(F.g.position);d.y=0;const L=d.length(),step=1.5*dt;
  if(L<=step){F.g.position.x=tgt.x;F.g.position.z=tgt.z;F.path.shift();if(!F.path.length){F.path=null}}
  else{d.multiplyScalar(1/L);F.g.position.addScaledVector(d,step);const yaw=Math.atan2(d.x,d.z),q=new T.Quaternion().setFromAxisAngle(Y,yaw);F.g.quaternion.slerp(q,Math.min(1,dt*10))}return true}
 if(F.hold>0){F.hold-=dt;return true}
 if(F.q){const s=F.q.shift();if(!s){F.q=null;F.busy=false;F.keepKuv=false;seat(F);return false}
  if(s.fn)s.fn();if(s.pop)popTo(F,s.pop);if(s.walk){F.path=s.walk.map(p=>p.clone());play(F,s.clip||'gaa');F.mode='walk'}
  if(s.do){if(s.yaw!==undefined)F.g.quaternion.setFromAxisAngle(Y,s.yaw);play(F,s.do,{force:true});F.hold=s.t;faceSet(F,s.face||'glad')}
  if(s.kuv!==undefined){F.keepKuv=s.kuv}return true}
 return false}
/* ---------- parring af data og figurer ---------- */
const stat=a=>{if(!a)return'klar';if(a.aktiv===false||a.status==='pause'||a.status==='slukket')return'sov';
 if(a.status==='fejl'||B.unreadErrs().some(l=>l.agent===a.id&&l.niveau==='fejl'))return'fejl';
 const s=B.stOf(a);return s==='arbejder'?'arbejder':s==='venter'?'venter':'klar'};
const STT={arbejder:'arbejder',klar:'klar',fejl:'har en fejl',sov:'sover',venter:'venter'};
const prevSt=new Map(),seenMsg=new Set(),seenLog=new Set(),seenAg=new Set(),newAg=new Map();let seeded=false;
let couriers=[],vans=[],confetti=null,env=false;
function sync(){
 const S=B.S;
 const key=houses.length?'':'x';
 const k=JSON.stringify([S.cos.map(c=>[c.id,c.navn,c.raekkefoelge]),S.ags.map(a=>[a.id,a.virksomhed,a.navn])]);
 if(k!==hKey){hKey=k;buildCity()}
 const alive=new Set();
 for(const h of houses){h.agents=h.agents.map(a=>S.ags.find(x=>x.id===a.id)||a);h.agents.forEach((a,i)=>{alive.add(a.id);let F=figs[a.id];
  if(!F){F=figs[a.id]=mkFig(a.id,a.id==='agent-boss',a.id)}
  const padI=h.kind==='boss'&&a.id==='agent-boss'?0:h.kind==='boss'?i:i;
  const moved=F.house!==h||F.padI!==padI;F.house=h;F.padI=h.kind==='boss'&&a.id!=='agent-boss'?i:padI;F.a=a;
  if(h.kind==='boss'&&a.id==='agent-boss')F.padI=0;
  const st=stat(a),old=prevSt.get(a.id);F.name=a.navn||a.id;
  if(old!==st||moved||!F.mode){const wasW=old==='arbejder';F.st=st;prevSt.set(a.id,st);
   if(!F.busy||(st!=='klar'&&F.q&&!F.pop&&F.mode!=='courier'&&F.mode!=='visit')){F.q=null;F.path=null;F.hold=0;F.busy=false;F.keepKuv=false;seat(F)}
   if(seeded&&wasW&&st==='klar'&&!RM()&&!F.busy&&h.kind!=='build')cheer(F)}
  else F.st=st;
  if(seeded&&!seenAg.has(a.id)&&!seenAg.has('_'+a.id)){newAg.set(h.id,Date.now()+90e3)}
  const age=Date.now()-B.ms(a.oprettet);if(a.oprettet&&age<864e5)newAg.set(h.id,Math.max(newAg.get(h.id)||0,Date.now()+864e5-age));
  seenAg.add(a.id)})}
 for(const id of Object.keys(figs))if(!alive.has(id)){const F=figs[id];F.g.parent.remove(F.g);proxies.splice(proxies.indexOf(F.hit),1);F.lab&&F.lab.remove();delete figs[id];prevSt.delete(id)}
 // beskeder: budbringer
 for(const m of S.msgs){if(seenMsg.has(m.id+m.status))continue;seenMsg.add(m.id+m.status);
  if(seeded&&m.status==='startet'&&Date.now()-B.ms(m.tid)<6e5)courier(m.til)}
 for(const l of S.log){if(seenLog.has(l.id))continue;seenLog.add(l.id);
  if(seeded&&l.niveau==='vejledning'&&l.agent&&l.til)guide(l.agent,l.til)}
 const pend=B.pending().length>0;if(pend!==env){env=pend;envelope()}
 if(S.ready.ags&&S.ready.msgs&&S.ready.log)seeded=true;for(const id of alive)seenAg.add(id);
 // vans
 houses.forEach(h=>{const until=newAg.get(h.id)||0,v=vans.find(x=>x.h===h);
  if(until>Date.now()&&!v&&h.kind!=='build'){const f=furn('flyttebil');f.position.copy(h.doorOut).addScaledVector(h.right,-5).addScaledVector(h.fwd,1.5);f.position.y=0;f.rotation.y=h.face+Math.PI/2;dyn.add(f);vans.push({h,f,until})}
  else if(v&&until<=Date.now()){dyn.remove(v.f);vans.splice(vans.indexOf(v),1)}else if(v)v.until=until});
 vans=vans.filter(v=>v.f.parent);
 updLabels();updList();setScreens();
}
function houseOf(id){return houses.find(h=>h.agents.some(a=>a.id===id)||h.id===id)}
function courier(to){const th=houseOf(to),bh=houses[0];if(!th||!bh||th===bh||RM()||couriers.length>5)return;
 const F=mkFig('_c'+Math.random(),false,'c'+couriers.length+to);F.mode='courier';F.name='Bud';F.hit.userData.fig=null;couriers.push(F);
 F.st='klar';play(F,'bær_kuvert');faceSet(F,'glad');F.g.position.copy(bh.doorOut);
 enq(F,[{walk:[th.doorOut],clip:'bær_kuvert'},{do:'vink',t:1.2,keepKuv:1},{pop:()=>{}},{fn:()=>{F.dead=1}}]);F.seatFn=()=>{}}
function guide(from,to){const F=figs[from],th=houseOf(to);if(!F||!th||F.house===th||F.busy||RM()||F.st==='sov')return;
 const h=F.house,back=F.mode==='seat'?F.g.position.clone():null;
 enq(F,[{pop:()=>{F.g.position.copy(h.doorOut);F.mode='visit'}},{walk:[th.doorOut.clone().addScaledVector(th.right,1.4)],clip:'gaa'},{do:'snak',t:4,yaw:th.face+Math.PI},{walk:[h.doorOut],clip:'gaa'},{pop:()=>seat(F)}])}
function cheer(F){F.busy=true;confettiAt(F.g.position);F.q=[{do:'jubel',t:2.2},{fn:()=>{}}]}
let envF=null;
function envelope(){const F=figs['agent-boss'];if(!F||!F.house||F.house.kind!=='boss')return;
 if(env&&!RM()){if(F.busy&&F.mode!=='seat'&&F.mode!=='stand')return;const h=F.house;F.busy=true;F.mode='env';F.env=true;
  F.q=[{pop:()=>{F.g.position.copy(h.doorOut).addScaledVector(h.right,2);F.g.quaternion.setFromAxisAngle(Y,h.face)}},{fn:()=>{F.keepKuv=true;play(F,'vink',{force:true});faceSet(F,'glad');F.mode='env';F.hold=1e9}}]}
 else if(env&&RM()){F.env=true;F.g.position.copy(F.house.doorOut).addScaledVector(F.house.right,2);F.keepKuv=true;play(F,'vink');F.mode='env'}
 else if(F.env){F.env=false;F.keepKuv=false;F.hold=0;F.q=[{pop:()=>seat(F)}];F.busy=true}}
/* ---------- partikler ---------- */
const NP=tier==='phone'||RM()?0:tier==='ipad'?120:260,winter=[11,0,1].includes(new Date().getMonth());
let snow=null;
if(NP&&winter){const g=new T.BufferGeometry(),p=new Float32Array(NP*3);for(let i=0;i<NP;i++){p[i*3]=(Math.random()-.5)*110;p[i*3+1]=Math.random()*26;p[i*3+2]=(Math.random()-.5)*95}
 g.setAttribute('position',new T.BufferAttribute(p,3));snow=new T.Points(g,new T.PointsMaterial({color:0xffffff,size:.22,transparent:true,opacity:.9,fog:false,depthWrite:false}));snow.frustumCulled=false;scene.add(snow)}
const NC=tier==='phone'||RM()?0:80;
if(NC){const g=new T.BufferGeometry(),p=new Float32Array(NC*3).fill(-999),c=new Float32Array(NC*3);g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('color',new T.BufferAttribute(c,3));
 confetti={pts:new T.Points(g,new T.PointsMaterial({size:.2,vertexColors:true,fog:false,depthWrite:false})),vel:new Float32Array(NC*3),life:new Float32Array(NC),n:0};confetti.pts.frustumCulled=false;scene.add(confetti.pts)}
function confettiAt(pos){if(!confetti)return;const C=['#ff5a5f','#ffd23f','#3ccfab','#4a90e2','#c77dff'].map(x=>new T.Color(x)),P=confetti.pts.geometry.attributes;
 for(let k=0;k<28;k++){const i=confetti.n++%NC;P.position.setXYZ(i,pos.x,pos.y+1.4,pos.z);confetti.vel[i*3]=(Math.random()-.5)*5;confetti.vel[i*3+1]=4+Math.random()*4;confetti.vel[i*3+2]=(Math.random()-.5)*5;confetti.life[i]=1.8;const c=C[k%5];P.color.setXYZ(i,c.r,c.g,c.b)}P.position.needsUpdate=P.color.needsUpdate=true}
/* ---------- labels (HTML over 3D) ---------- */
function sh(s,n=30){s=String(s||'');return s.length>n?s.slice(0,n-1)+'…':s}
function buildLabels(){LAB.querySelectorAll('.byname,.bytav').forEach(e=>e.remove());
 for(const h of houses){const b=document.createElement('button');b.className='byname';b.type='button';b.textContent=h.name;b.setAttribute('aria-label','Åbn '+h.name);b.addEventListener('click',e=>{e.stopPropagation();snd(520);h.open()});LAB.appendChild(b);h.nameEl=b;
  if(h.tavle){const t=document.createElement('div');t.className='bytav';LAB.appendChild(t);h.tavEl=t}}
 updLabels()}
function updLabels(){const S=B.S,d0=new Date();d0.setHours(0,0,0,0);
 for(const h of houses){if(!h.tavEl)continue;const ids=new Set(h.agents.map(a=>a.id).concat(h.co?[h.co.id]:[]));
  const ms=S.msgs.filter(m=>ids.has(m.til)&&B.ms(m.tid)>=d0.getTime());const done=ms.filter(m=>m.status==='svaret').length;
  h.tavEl.textContent=ms.length+' i dag · '+done+' færdige';h.tavEl.title='Opgaver i dag / færdige'}
 for(const id in figs){const F=figs[id];if(!F.lab){F.lab=document.createElement('div');F.lab.className='bybub';LAB.appendChild(F.lab)}
  const a=F.a||{};let t='',cls='bybub';
  if(F.mode==='env'||F.env){t='Forslag venter';cls+=' env'}
  else if(F.st==='fejl'){t='!';cls+=' err'}else if(F.st==='sov'){t='Zzz';cls+=' zzz'}
  else if(F.st==='arbejder'&&F.mode!=='visit'){t=sh(a.nu||a.trin||'Arbejder…',28)}
  if(F.lab._t!==t+cls){F.lab._t=t+cls;F.lab.textContent=t;F.lab.className=cls;F.lab.hidden=!t;F.lab.onclick=F.env?()=>B.go('forslag'):null}}}
function updList(){const ul=$('#bylist');ul.textContent='';for(const h of houses){const li=document.createElement('li'),b=document.createElement('button');b.type='button';b.textContent='Åbn '+h.name;b.onclick=()=>h.open();li.appendChild(b);ul.appendChild(li)}for(const id in figs){const F=figs[id];if(!F.a)continue;const li=document.createElement('li'),b=document.createElement('button');b.type='button';b.textContent='Skriv til '+F.name+' – '+(STT[F.st]||F.st);b.onclick=()=>B.openAgent(F.id);li.appendChild(b);ul.appendChild(li)}}
function setScreens(){for(const h of houses){if(!h.screens)continue;h.pads.forEach((p,i)=>{const m=h.screens[i];if(!m)return;
 const on=Object.values(figs).some(F=>F.house===h&&F.padI===i&&F.st==='arbejder'&&F.mode==='seat');
 m.emissive.set(on?0x8ee0ff:0x000000);m.emissiveIntensity=on?1.4:0;m.color.set(on?0xbfe8ff:0x2a3441)})}}
/* ---------- kamera ---------- */
let defD=60,fly=null;const DEF_T=V(0,0,-1);
function fit(){const w=wrap.clientWidth||800,h=wrap.clientHeight||500,a=w/h;renderer.setSize(w,h,false);cam.aspect=a;cam.updateProjectionMatrix();
 const t=Math.tan(cam.fov*Math.PI/360),hw=Math.max(...houses.map(x=>Math.abs(x.slot[0])),20)+3,hz=Math.max(...houses.map(x=>Math.abs(x.slot[1])),14)+3;defD=Math.max(hw*(a<1.1?.7:1)/(t*a),hz*(a<1.1?.92:1)/(1.25*t));controls.maxDistance=defD*1.3;controls.minDistance=12;
 if(!fit.done||fit.R!==cityR){fit.done=1;fit.R=cityR;resetCam(true)}}
function camPos(target,d,az=.12,pol=.9){return V(target.x+Math.sin(pol)*Math.sin(az)*d,target.y+Math.cos(pol)*d,target.z+Math.sin(pol)*Math.cos(az)*d)}
function flyTo(target,d,az,pol,instant){const to={t:target.clone(),p:camPos(target,d,az,pol)};
 if(instant||RM()){controls.target.copy(to.t);cam.position.copy(to.p);controls.update();return}
 fly={k:0,ft:controls.target.clone(),fp:cam.position.clone(),to}}
function resetCam(i){flyTo(DEF_T,defD,.12,.9,i)}
function flyHouse(h){flyTo(h.cen.clone().setY(0),24,.12,.85)}
/* ---------- picking ---------- */
const ray=new T.Raycaster(),ndc=new T.Vector2();let down=null;
function pickAt(cx,cy){const r=cv.getBoundingClientRect();ndc.set((cx-r.left)/r.width*2-1,-((cy-r.top)/r.height)*2+1);ray.setFromCamera(ndc,cam);
 const hf=ray.intersectObjects(proxies.filter(p=>p.userData.fig),false)[0];if(hf)return{fig:hf.object.userData.fig};
 const roots=houses.map(h=>h.root).filter(Boolean),hh=ray.intersectObjects(roots,true)[0];
 if(hh){let o=hh.object;while(o&&!o.userData.house)o=o.parent;if(o)return{house:o.userData.house}}return null}
cv.addEventListener('pointerdown',e=>{down={x:e.clientX,y:e.clientY,t:performance.now()};audioStart()});
cv.addEventListener('click',e=>{if(!down)return;const m=Math.hypot(e.clientX-down.x,e.clientY-down.y),dt=performance.now()-down.t;down=null;if(m>8||dt>700)return;
 const p=pickAt(e.clientX,e.clientY);if(!p)return;snd(660);
 if(p.fig){const F=p.fig;if(F.env){B.go('forslag')}else B.openAgent(F.id)}else p.house.open()});
let hoverT=0;cv.addEventListener('pointermove',e=>{if(e.pointerType==='touch'||e.buttons)return;const n=performance.now();if(n-hoverT<80)return;hoverT=n;cv.style.cursor=pickAt(e.clientX,e.clientY)?'pointer':'grab'});
/* ---------- minikort ---------- */
const mini=$('#bymini'),mctx=mini.getContext('2d');
function drawMini(){const w=mini.width,h=mini.height,sc=w/(cityR*2.3);mctx.clearRect(0,0,w,h);mctx.fillStyle='rgba(120,200,100,.55)';mctx.fillRect(0,0,w,h);
 mctx.fillStyle='rgba(235,225,190,.9)';mctx.fillRect(w/2-4*sc,h/2-4*sc,8*sc,8*sc);
 for(const hs of houses){const x=w/2+hs.slot[0]*sc,y=h/2+hs.slot[1]*sc,hot=hs.agents.some(a=>figs[a.id]&&figs[a.id].st==='arbejder');
  mctx.beginPath();mctx.arc(x,y,hs.kind==='boss'?6:5,0,7);mctx.fillStyle=hs.kind==='boss'?'#f2b632':`hsl(${hue(hs.id)} 70% 50%)`;mctx.fill();mctx.lineWidth=hot?3:1.5;mctx.strokeStyle=hot?'#fff':'rgba(0,0,0,.35)';mctx.stroke();
  const E=hs.agents.some(a=>figs[a.id]&&figs[a.id].st==='fejl');if(E){mctx.beginPath();mctx.arc(x+5,y-5,3,0,7);mctx.fillStyle='#e5484d';mctx.fill()}}
 const tx=w/2+controls.target.x*sc,ty=h/2+controls.target.z*sc;mctx.strokeStyle='#fff';mctx.lineWidth=2;mctx.strokeRect(tx-9,ty-7,18,14)}
mini.addEventListener('click',e=>{const r=mini.getBoundingClientRect(),sc=mini.width/(cityR*2.3),k=mini.width/r.width,x=((e.clientX-r.left)*k-mini.width/2)/sc,z=((e.clientY-r.top)*k-mini.height/2)/sc;
 let b=null,bd=1e9;for(const h of houses){const d=Math.hypot(h.slot[0]-x,h.slot[1]-z);if(d<bd){bd=d;b=h}}if(b&&bd<9){snd(520);flyHouse(b)}else resetCam()});
$('#byreset').addEventListener('click',()=>resetCam());
/* ---------- lyd (fra som standard) ---------- */
let actx=null,soundOn=false;try{soundOn=localStorage.getItem('agentboss-by-lyd')==='1'}catch(e){}
const sb=$('#bysound');const sbl=()=>{sb.textContent='Lyd: '+(soundOn?'til':'fra');sb.setAttribute('aria-pressed',soundOn)};sbl();
function audioStart(){if(soundOn&&!actx){try{actx=new(window.AudioContext||window.webkitAudioContext)()}catch(e){soundOn=false}}if(actx&&actx.state==='suspended')actx.resume().catch(()=>{})}
sb.addEventListener('click',()=>{soundOn=!soundOn;try{localStorage.setItem('agentboss-by-lyd',soundOn?'1':'0')}catch(e){}if(soundOn)audioStart();sbl();snd(880)});
function snd(f,d=.09,type='sine',v=.05,to){if(!soundOn||!actx||actx.state!=='running')return;const o=actx.createOscillator(),g=actx.createGain(),t=actx.currentTime;o.type=type;o.frequency.setValueAtTime(f,t);if(to)o.frequency.exponentialRampToValueAtTime(to,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(g).connect(actx.destination);o.start(t);o.stop(t+d+.02)}
let sT=0,bT=0;function ambient(now){if(!soundOn||!actx)return;
 if(now>sT){sT=now+250+Math.random()*350;if(Object.values(figs).some(F=>F.st==='arbejder'&&F.mode==='seat'))snd(1800+Math.random()*900,.03,'square',.012)}
 if(now>bT){bT=now+3500+Math.random()*5000;if(sun>.5){const f=2200+Math.random()*1200;snd(f,.12,'sine',.03,f*1.5);setTimeout(()=>snd(f*1.2,.1,'sine',.025,f*1.7),160)}}}
/* ---------- væg-fade ---------- */
const bx=new T.Box3(),rr=new T.Ray(),hp=V(0,0,0);
function fadeWalls(dt){const heads=[];for(const id in figs){const F=figs[id];if(F.g.visible&&F.house)heads.push([F,F.g.position.clone().setY(F.g.position.y+.7)])}
 for(const h of houses){for(const m of h.walls){if(m.userData.box===undefined){bx.setFromObject(m);m.userData.box=bx.clone()}
  let hide=false;if(heads.length&&m.userData.box){for(const[F,p]of heads){if(F.house!==h)continue;const d=p.clone().sub(cam.position),L=d.length();rr.set(cam.position,d.multiplyScalar(1/L));const hit=rr.intersectBox(m.userData.box,hp);if(hit&&hit.distanceTo(cam.position)<L-.25){hide=true;break}}}
  const tgt=hide?.12:1;let o=m.userData.op;if(Math.abs(o-tgt)>.01){o+=(tgt-o)*Math.min(1,dt*(RM()?20:9));m.userData.op=o;m.material.opacity=o;m.material.depthWrite=o>.6}}}}
/* ---------- løkke ---------- */
let running=false,vis=true,raf=0,last=performance.now(),frame=0,acc=0,fpsT=0,fpsN=0,fpsFail=0,fps=60;
const ndcV=V(0,0,0);
function project(el,p,dy){ndcV.copy(p);ndcV.y+=dy;ndcV.project(cam);const w=wrap.clientWidth,h=wrap.clientHeight;const off=ndcV.z>1||Math.abs(ndcV.x)>1.1||Math.abs(ndcV.y)>1.1;el.style.visibility=off?'hidden':'';if(!off)el.style.transform=`translate(${((ndcV.x+1)/2*w).toFixed(1)}px,${((1-ndcV.y)/2*h).toFixed(1)}px) translate(-50%,-100%)`}
function tick(now){raf=0;if(!(vis&&!document.hidden&&card&&!card.hidden)){running=false;return}
 const dt=Math.min((now-last)/1000,.1);last=now;frame++;
 // fps-vagt på telefon
 fpsT+=dt;fpsN++;if(fpsT>=3){fps=fpsN/fpsT;if(tier==='phone'&&!window.__byNoGuard&&fps<20&&++fpsFail>=1&&!fpsGuard.off){fpsGuard.off=1;fallback('for lav FPS ('+fps.toFixed(0)+')');return}fpsT=0;fpsN=0}
 if(fly){fly.k=Math.min(1,fly.k+dt/.9);const e=fly.k<.5?2*fly.k*fly.k:1-Math.pow(-2*fly.k+2,2)/2;controls.target.lerpVectors(fly.ft,fly.to.t,e);cam.position.lerpVectors(fly.fp,fly.to.p,e);if(fly.k>=1)fly=null}
 controls.update();
 // figurer
 acc+=dt;const upd=tier!=='phone'||frame%2===0;
 for(const id in figs)stepF(figs[id],dt);
 for(const F of couriers)stepF(F,dt);
 couriers=couriers.filter(F=>{if(F.dead){F.g.parent.remove(F.g);F.lab&&F.lab.remove();const i=proxies.indexOf(F.hit);if(i>=0)proxies.splice(i,1);return false}return true});
 if(upd){const d=acc;acc=0;if(!RM()){for(const id in figs)figs[id].mix.update(d);for(const F of couriers)F.mix.update(d)}}
 // udtryk
 for(const F of Object.values(figs).concat(couriers)){if(!F.heads)continue;for(const k in F.fv){const t=F.face[k]||0;F.fv[k]+=(t-F.fv[k])*Math.min(1,dt*(RM()?30:8));for(const hd of F.heads){const i=hd.morphTargetDictionary[k];if(i!==undefined)hd.morphTargetInfluences[i]=F.fv[k]}}}
 // partikler
 if(snow){const p=snow.geometry.attributes.position;for(let i=0;i<NP;i++){let y=p.getY(i)-dt*(1+(i%5)*.25);p.setY(i,y<0?26:y);p.setX(i,p.getX(i)+Math.sin(now/1500+i)*dt*.4)}p.needsUpdate=true}
 if(confetti){const P=confetti.pts.geometry.attributes.position;let any=false;for(let i=0;i<NC;i++){if(confetti.life[i]<=0)continue;any=true;confetti.life[i]-=dt;confetti.vel[i*3+1]-=9*dt;P.setXYZ(i,P.getX(i)+confetti.vel[i*3]*dt,Math.max(.05,P.getY(i)+confetti.vel[i*3+1]*dt),P.getZ(i)+confetti.vel[i*3+2]*dt);if(confetti.life[i]<=0)P.setXYZ(i,0,-999,0)}if(any)P.needsUpdate=true}
 if(frame%(tier==='phone'?8:4)===0)fadeWalls(dt*(tier==='phone'?8:4));
 // labels
 if(upd){for(const id in figs){const F=figs[id];if(F.lab&&!F.lab.hidden)project(F.lab,F.g.position,F.mode==='seat'||F.mode==='sleep'?1.35:1.75)}
  for(const h of houses){if(h.nameEl){h.nameEl.style.display=tier==='phone'&&cam.position.distanceTo(controls.target)>defD*.8?'none':'';hp2.copy(h.doorOut).addScaledVector(h.fwd,2.4);project(h.nameEl,hp2,.1)}if(h.tavEl&&h.tavle){const z=cam.position.distanceTo(controls.target)<defD*.72;h.tavEl.style.display=z?'':'none';if(z)project(h.tavEl,h.tavle.p,1.25)}}}
 if(frame%20===0)drawMini();
 ambient(now);
 renderer.render(scene,cam);
 raf=requestAnimationFrame(tick)}
const fpsGuard={},hp2=V(0,0,0);
function stepF(F,dt){const busy=runQ(F,dt);
 if(!busy&&F.mode==='seat'&&F.st==='klar'&&F.next&&performance.now()>F.next&&!F.busy){F.next=performance.now()+12000+Math.random()*15000;coffeeTrip(F)}}
function wake(){if(!running&&vis&&!document.hidden&&!card.hidden){running=true;last=performance.now();raf=requestAnimationFrame(tick)}}
new IntersectionObserver(e=>{vis=e[e.length-1].isIntersecting;wake()}).observe(wrap);
document.addEventListener('visibilitychange',wake);
new ResizeObserver(()=>{fit();wake()}).observe(wrap);
/* ---------- start ---------- */
const api=window.BY={update(){if(!B.S.ready.ags)return;sync();wake()},
 dbg:()=>({tier,houses:houses.map(h=>({id:h.id,src:h.src,kind:h.kind,n:h.agents.length,feat:!!h.feat})),figs:Object.values(figs).map(F=>({id:F.id,mode:F.mode,st:F.st,clip:F.clip,label:F.lab&&F.lab.hidden===false?F.lab.textContent:'',kuv:F.kuv&&F.kuv.visible,pos:F.g.position.toArray().map(x=>+x.toFixed(1)),busy:F.busy,face:Object.keys(F.face)[0]||''})),couriers:couriers.length,vans:vans.length,env,sun,snow:!!snow,audio:!!actx,sound:soundOn,fps,walls:houses.reduce((s,h)=>s+(h.walls?h.walls.length:0),0),wallFaded:houses.reduce((s,h)=>s+(h.walls?h.walls.filter(m=>m.userData.op<.9).length:0),0),confetti:confetti?confetti.life.filter(x=>x>0).length:0,tris:renderer.info.render.triangles,calls:renderer.info.render.calls}),
 fly:id=>{const h=houses.find(x=>x.id===id);h&&flyHouse(h)},click:(id)=>{const F=figs[id];if(F){const v=F.g.position.clone().setY(.8).project(cam),r=cv.getBoundingClientRect();return[r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]}},
 hpos:id=>{const h=houses.find(x=>x.id===id);if(!h)return null;const v=h.cen.clone().setY(1).project(cam),r=cv.getBoundingClientRect();return[r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]}};
fit();api.update();wake();
})();
