import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const bin=path.join(root,'node_modules/@remotion/compositor-win32-x64-msvc');
const output=path.join(root,'output');
const mode=process.argv[2]??'preview';
const input=path.join(output,mode==='preview'?'DryStock_Preview.mp4':'DryStock_Visual_Master_Pending_Narration.mp4');
const frames=[100,315,449,450,620,1049,1050,1320,1700,1949,1950,2140,2380,2640,2870,3100,3149,3150,3370,3650,3899,3900,4160,4500,4850,4949,4950,5050,5249];
const folder=path.join(output,mode+'-qa');fs.mkdirSync(folder,{recursive:true});
for(const [index,frame] of frames.entries()){
 const seconds=Math.max(0,(frame-.25)/30).toFixed(9);
 const result=spawnSync(path.join(bin,'ffmpeg.exe'),['-hide_banner','-loglevel','error','-y','-ss',seconds,'-i',input,'-frames:v','1','-threads','1',path.join(folder,`frame-${String(index+1).padStart(2,'0')}.png`)],{encoding:'utf8'});
 if(result.status!==0)throw new Error(result.stderr);
}
fs.writeFileSync(path.join(folder,'frames.json'),JSON.stringify(frames.map((frame,i)=>({frame,seconds:frame/30,file:`frame-${String(i+1).padStart(2,'0')}.png`})),null,2));
console.log(JSON.stringify({extracted:frames.length,mode}));
