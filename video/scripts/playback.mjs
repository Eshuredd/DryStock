import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {openBrowser} from '@remotion/renderer';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const file=path.join(root,'output','DryStock_Visual_Master_Pending_Narration.mp4');
const size=fs.statSync(file).size;
const server=http.createServer((req,res)=>{
 if(req.url==='/film.mp4'){
  if(req.headers.range){const [s,e]=req.headers.range.replace('bytes=','').split('-');const start=Number(s)||0;const end=e?Math.min(Number(e),size-1):size-1;
   res.writeHead(206,{'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Range':`bytes ${start}-${end}/${size}`,'Content-Length':end-start+1});fs.createReadStream(file,{start,end}).pipe(res);
  }else{res.writeHead(200,{'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Length':size});fs.createReadStream(file).pipe(res);}
 }else{res.writeHead(200,{'Content-Type':'text/html'});res.end('<!doctype html><html><body style="margin:0;background:#102d22"><video id="film" muted controls preload="auto" style="width:100vw;height:100vh" src="/film.mp4"></video></body></html>');}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const browser=await openBrowser('chrome',{browserExecutable:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
try{
 const page=await browser.newPage({context:()=>null,logLevel:'error',indent:false,pageIndex:0,onBrowserLog:null,onLog:()=>{}});
 await page.goto({url:`http://127.0.0.1:${server.address().port}/`,timeout:30000});
 const result=await page.evaluate(async()=>{
  const v=document.querySelector('video');
  const wait=(event)=>new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(new Error('Video '+event+' timeout')),10000);v.addEventListener(event,()=>{clearTimeout(timer);resolve();},{once:true});});
  if(v.readyState<1)await wait('loadedmetadata');
  await v.play();const before=v.currentTime;await new Promise(r=>setTimeout(r,1200));const after=v.currentTime;v.pause();
  if(after<=before||v.error)throw new Error('Video did not play normally');
  const seeks=[];
  for(const seconds of [0.5,15,35,65,105,130,165,174.5]){
   const ready=wait('seeked');v.currentTime=seconds;await ready;
   seeks.push({requested:seconds,actual:v.currentTime,readyState:v.readyState,error:v.error?.code??null});
  }
  return {duration:v.duration,width:v.videoWidth,height:v.videoHeight,playback_advanced_seconds:after-before,seeks};
 });
 fs.writeFileSync(path.join(root,'output','playback-verification.json'),JSON.stringify({local_browser_playback:'passed',browser:'Local Google Chrome',external_requests:false,...result},null,2));
 console.log(JSON.stringify({local_browser_playback:'passed',duration:result.duration,seeks:result.seeks.length}));
 await page.close();
}finally{await browser.close({silent:true});server.close();}
