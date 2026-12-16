function validate(s,e){if(!s||typeof s.epoch!=='string'||s.epoch.length>80||typeof s.mode!=='string'||s.mode.length>80||!Number.isSafeInteger(s.drops)||s.drops<0||!s.visual||!/^#[0-9a-f]{6}$/i.test(s.visual.color)||typeof s.visual.color!=='string'||!Number.isFinite(s.visual.flow)||s.visual.flow<.1||s.visual.flow>1||!Number.isFinite(s.visual.gravity)||s.visual.gravity<0||s.visual.gravity>1||!['arc','spiral'].includes(s.visual.pattern)||!Array.isArray(e)||e.length>1000||!e.every(x=>x&&typeof (x.title||x.id)==='string'&&(x.title||x.id).length<=200))throw Error('Invalid exhibition data');}
async function load(path){const r=await fetch(path,{redirect:'error'});if(!r.ok||!r.body)throw Error('Unavailable');const reader=r.body.getReader();let size=0;const decoder=new TextDecoder();let value='';try{while(true){const {done,value:chunk}=await reader.read();if(done)break;size+=chunk.byteLength;if(size>262144)throw Error('Data limit');value+=decoder.decode(chunk,{stream:true});}return JSON.parse(value+decoder.decode());}finally{await reader.cancel();}}


const c=document.querySelector('canvas'),ctx=c.getContext('2d'),flow=document.querySelector('#flow'),grav=document.querySelector('#gravity'),mood=document.querySelector('#mood'),pause=document.querySelector('#pause');
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let w=0,h=0,ripple=0,px=0,py=0,raf=0,paused=reduced.matches,t=0,previous=0;
let recorded={color:'#89d7ea',flow:.65,gravity:.5,pattern:'arc'};
const particles=Array.from({length:650},(_,i)=>({a:(i*0.61803398875)%1,k:(i*0.41421356)%1,s:i%2?1:-1,v:.0015+(i%17)*.0002,phase:i*2.39996}));
function render(dt=0){
 ctx.fillStyle=dt?'rgba(5,10,18,.20)':'#050a12';ctx.fillRect(0,0,w,h);
 t+=dt*.012;const f=Number(flow.value)/100,g=Number(grav.value)/100,m=mood.value;
 for(const p of particles){p.a=(p.a+p.v*(.2+f*1.6)*dt)%1;const a=p.a,k=p.k;let x=w/2+p.s*a*w*(.025+k*.35),y=h*.86-Math.sin(a*Math.PI)*h*(.18+k*.66)*(1.2-g*.65);
 if(m==='chaos'){x+=Math.sin(a*16+p.phase+t)*w*.09;y+=Math.cos(a*12+p.phase+t)*25}
 if(m==='organic'){const z=Math.sin(p.phase+t*.12),perspective=.78+.22*z; x=w/2+(x-w/2)*perspective+Math.sin(a*7+t*.45+p.phase)*w*.035*Math.sin(a*Math.PI)+Math.sin(t*.3)*a*w*.045;y=h*.86+(y-h*.86)*(.86+.14*z)+Math.cos(a*9+p.phase+t*.25)*h*.018*Math.sin(a*Math.PI);}
 if(m==='dream')x+=Math.sin(a*6+t+p.phase)*w*.025;
 if(m==='silence'){x=w/2+(x-w/2)*.55;y=h*.86+(y-h*.86)*.38}
 if(m==='alien'||(m==='recorded'&&recorded.pattern==='spiral'))x+=Math.sin(a*13+t)*w*.08;
 const d=Math.hypot(x-px,y-py),push=ripple*Math.exp(-d/85)*1.8;x+=(x-px)*push;y+=(y-py)*push;
 const hue=m==='chaos'?32+k*35:m==='alien'?270+k*90:m==='organic'?185+k*32:175+k*45;
 ctx.fillStyle=m==='recorded'?recorded.color:'hsl('+hue+',75%,'+(60+k*30)+'%)';ctx.globalAlpha=Math.sin(a*Math.PI)*(.25+k*.65);ctx.beginPath();ctx.arc(x,y,.4+k*1.45,0,Math.PI*2);ctx.fill();}
 ctx.globalAlpha=1;if(ripple>.01){ctx.strokeStyle='rgba(180,230,255,'+(ripple*.4)+')';ctx.beginPath();ctx.arc(px,py,8+(1-ripple)*130,0,Math.PI*2);ctx.stroke();ripple*=Math.pow(.97,dt);}
}
function frame(now){raf=0;const dt=previous?Math.min(2,(now-previous)/16.67):1;previous=now;render(dt);schedule();}
function schedule(){if(!raf&&!paused&&!document.hidden)raf=requestAnimationFrame(frame);}
function sync(){if(raf)cancelAnimationFrame(raf);raf=0;previous=0;pause.textContent=paused?'Resume motion':'Pause motion';pause.setAttribute('aria-pressed',String(paused));render();schedule();}
function resize(){w=c.clientWidth;h=c.clientHeight;const d=Math.min(devicePixelRatio||1,2);c.width=Math.round(w*d);c.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);render();}
function touch(x,y){px=x;py=y;ripple=1;render();}
c.addEventListener('pointerdown',e=>{const b=c.getBoundingClientRect();touch(e.clientX-b.left,e.clientY-b.top);});
document.querySelector('#touch').addEventListener('click',()=>touch(w/2,h*.55));
pause.addEventListener('click',()=>{paused=!paused;sync();});
reduced.addEventListener('change',()=>{paused=reduced.matches;sync();});
document.addEventListener('visibilitychange',sync);
for(const control of [flow,grav,mood])control.addEventListener('input',()=>render());
function reset(){flow.value=recorded.flow*100;grav.value=recorded.gravity*100;mood.value='recorded';ripple=0;render();}
document.querySelector('#reset').addEventListener('click',reset);
resize();new ResizeObserver(resize).observe(c);sync();
Promise.all([load('state.json'),load('events.json')]).then(([s,e])=>{validate(s,e);recorded=s.visual;reset();document.querySelector('#status').textContent=s.epoch+' / '+s.drops+' autonomous drops / '+s.mode;document.querySelector('#memory').textContent=e.length?e.map(x=>x.title||x.id).join(' · '):'No autonomous events recorded yet.'}).catch(()=>{document.querySelector('#status').textContent='Local visual study — state unavailable';document.querySelector('#memory').textContent='Archive unavailable.'});
