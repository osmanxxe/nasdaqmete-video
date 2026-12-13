const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const http=require('http'),fs=require('fs'),path=require('path'),cp=require('child_process');
const srv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':'text/html; charset=utf-8'});fs.createReadStream(f).pipe(r)});
(async()=>{await new Promise(o=>srv.listen(0,o));
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:720,height:1280}});p.on('console',m=>console.log('C',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${srv.address().port}/work/index.html`);await p.waitForFunction('window.ready',null,{timeout:60000});await p.evaluate('document.fonts.ready');
const [mode,...rest]=process.argv.slice(2);
if(mode==='stills'){for(const t of rest){const s=Date.now();await p.evaluate(t=>renderAt(t),+t);await p.screenshot({path:`st_${t}.jpg`,type:'jpeg',quality:90,timeout:120000});console.log(t,Date.now()-s,'ms')}}
else{const [from,to,out]=rest;const ff=cp.spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
 const cdp=await p.context().newCDPSession(p);
 for(let i=+from;i<+to;i++){await p.evaluate(t=>renderAt(t),i/30);const {data}=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:92});if(!ff.stdin.write(Buffer.from(data,'base64')))await new Promise(o=>ff.stdin.once('drain',o));if(i%150==0)console.log('f',i,new Date().toISOString().slice(11,19))}
 ff.stdin.end();await new Promise(o=>ff.on('close',o));console.log('done',out)}
await b.close();srv.close();})();
