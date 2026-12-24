import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = createRequire('/home/user/vardirhq/engine-752/')('playwright');
const [root, mode, out, scale='1'] = process.argv.slice(2);
const T={'.html':'text/html','.js':'text/javascript','.wasm':'application/wasm','.png':'image/png','.ttf':'font/ttf','.wav':'audio/wav','.ogg':'audio/ogg','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(new URL(q.url,'http://x').pathname).replace(/^\/g\//,'')||'index.html');
 const p=f.endsWith('/')||f===root?path.join(root,'index.html'):f; fs.readFile(p,(e,b)=>e?r.writeHead(404).end():r.writeHead(200,{'content-type':T[path.extname(p)]??'application/octet-stream'}).end(b));});
await new Promise(d=>srv.listen(0,d));
const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',args:['--enable-unsafe-webgpu','--enable-features=Vulkan','--use-angle=vulkan','--use-vulkan=swiftshader','--enable-gpu',...(process.env.REAL?['--window-size=500,892']:[]),'--ignore-gpu-blocklist','--no-sandbox',...(process.env.REAL?['--force-device-scale-factor='+process.env.REAL]:[])]});
const g=process.env.REAL?await(await b.newContext({viewport:null,hasTouch:true})).newPage():await b.newPage({viewport:{width:412,height:892},hasTouch:true,isMobile:true,deviceScaleFactor:+scale});
if(mode==='gl') await g.addInitScript(()=>{if(self.GPU)GPU.prototype.requestAdapter=()=>Promise.resolve(null)});
await g.addInitScript(()=>{window.__s=0;const o=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){if(this.buffer?.length>1&&this.context.state==='running')window.__s++;return o.apply(this,a)}});
await g.addInitScript(()=>{window.drawCounts={}; const P=self.WebGL2RenderingContext?.prototype; if(P) for(const k of Object.getOwnPropertyNames(P)){ let f; try{f=P[k]}catch{continue}; if(typeof f==='function') P[k]=function(...a){drawCounts[k]=(drawCounts[k]??0)+1; if(window.__seg){if(k==='viewport')__seg.push([a[2]+'x'+a[3],0,0]); if(/^draw(E|A)/.test(k)&&__seg.length){const q=__seg[__seg.length-1]; q[1]++; q[2]+=Math.round(k.startsWith('drawE')?a[1]*(a[4]??1)/3:a[2]*(a[3]??1)/3);}} if(/^draw(E|A)/.test(k)){const t=k.startsWith('drawE')?a[1]*(a[4]??1)/3:a[2]*(a[3]??1)/3; drawCounts.triangles=(drawCounts.triangles??0)+t;} return f.apply(this,a)} }});
g.on('response',r=>{if(r.status()>=400)console.log('404',r.url())}); g.on('console',m=>{if(/error|warn/.test(m.type()))console.log(m.type(),m.text().slice(0,300))}); g.on('pageerror',e=>console.log('pageerror',e.message));
const t0=Date.now(),say=(...a)=>console.log(((Date.now()-t0)/1000).toFixed(1),...a);
await g.goto(`http://127.0.0.1:${srv.address().port}/g/`);
await g.waitForFunction(()=>!document.querySelector('#sindri-loading'),null,{timeout:60000}).catch(()=>say('still loading'));
say('revealed',JSON.stringify(await g.evaluate(()=>[devicePixelRatio,innerWidth,innerHeight,document.querySelector('canvas').width,document.querySelector('canvas').height])));
const fps=()=>g.evaluate(()=>new Promise(d=>{let n=0,t=performance.now();const f=()=>{n++;performance.now()-t>3000?d((n/3).toFixed(1)):requestAnimationFrame(f)};f()}));
say('title fps',await fps()); await g.screenshot({path:`${out}-1.png`});
const [W,H]=await g.evaluate(()=>[innerWidth,innerHeight]); const c=await g.context().newCDPSession(g), touch=(type,x,y)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y}]});
const hold=+(process.env.HOLD??400);
await touch('touchStart',W/2,H*0.891); await g.waitForTimeout(hold); await touch('touchEnd'); await g.waitForTimeout(4000); await g.screenshot({path:`${out}-2.png`});
await touch('touchStart',W/2,H*.7); await touch('touchMove',W/2,H*.7+30); await touch('touchMove',W/2,H*.7+90); await g.waitForTimeout(3000); await g.screenshot({path:`${out}-3.png`}); await touch('touchEnd');
say('night fps',await fps(),'sounds',await g.evaluate(()=>window.__s)); 
if(process.env.PASSES){ const r=await g.evaluate(()=>new Promise(d=>{requestAnimationFrame(()=>{window.__seg=[];requestAnimationFrame(()=>{const s=window.__seg; window.__seg=null; d(s)})})})); console.log(r.filter(x=>x[1]).map(x=>x.join(' ')).join('\n')); }
if(process.env.CALLS){ const r=await g.evaluate(()=>new Promise(d=>{const a={...drawCounts}; let n=0; const f=()=>{if(++n<8)return requestAnimationFrame(f); const o={}; for(const k in drawCounts){const v=(drawCounts[k]-(a[k]??0))/8; if(v>=1)o[k]=+v.toFixed(1)} d(o)}; requestAnimationFrame(f)})); say('gl calls a frame',Object.values(r).reduce((x,y)=>x+y,0)-(r.triangles??0)); console.log(Object.entries(r).sort((x,y)=>y[1]-x[1]).slice(0,24).map(([k,v])=>k+' '+v).join('\n')); }
if(process.env.PROFILE){ await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval',{interval:200}); await c.send('Profiler.start');
 const n=await g.evaluate(()=>new Promise(d=>{let n=0,t=performance.now();const f=()=>{n++;performance.now()-t>6000?d(n):requestAnimationFrame(f)};f()}));
 const {profile:p}=await c.send('Profiler.stop'); const by=new Map(p.nodes.map(x=>[x.id,x])), self=new Map(); p.samples.forEach((id,i)=>self.set(id,(self.get(id)??0)+p.timeDeltas[i]));
 const kinds={}, names={}; for(const [id,t] of self){const f=by.get(id).callFrame, k=f.functionName==='(idle)'?'idle':f.functionName==='(program)'?'program':f.functionName==='(garbage collector)'?'gc':f.url.includes('wasm')?'wasm':'js'; kinds[k]=(kinds[k]??0)+t; const nm=k+' '+f.functionName; names[nm]=(names[nm]??0)+t;}
 // inclusive, by name
 const parent=new Map(); p.nodes.forEach(x=>x.children?.forEach(y=>parent.set(y,x.id))); const inc={}; for(const [id,t] of self){const seen=new Set(); for(let i=id;i!==undefined;i=parent.get(i)){const nm=by.get(i).callFrame.functionName; if(!seen.has(nm)){seen.add(nm); inc[nm]=(inc[nm]??0)+t;}}}
 const ms=t=>(t/1000/n).toFixed(2); say('frames',n,'ms a frame:',Object.entries(kinds).map(([k,t])=>k+' '+ms(t)).join('  '));
 for(const [k,t] of Object.entries(names).sort((a,b)=>b[1]-a[1]).slice(0,+(process.env.TOP??18))) console.log('  self',ms(t),k.slice(0,150));
 for(const [k,t] of Object.entries(inc).sort((a,b)=>b[1]-a[1]).slice(0,+(process.env.TOP??18)*2)) console.log('  all ',ms(t),k.slice(0,150)); }
await b.close(); srv.close();
