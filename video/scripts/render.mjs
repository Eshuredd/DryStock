import path from 'node:path';
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import {bundle} from '@remotion/bundler';
import {selectComposition,renderMedia,renderStill} from '@remotion/renderer';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const output=path.join(root,'output');fs.mkdirSync(output,{recursive:true});
const mode=process.argv[2]??'preview';
const browserExecutable=process.env.DRYSTOCK_VIDEO_BROWSER??'C:/Program Files/Google/Chrome/Application/chrome.exe';
const propsPath=path.join(root,'audio-props.json');
const inputProps=fs.existsSync(propsPath)?JSON.parse(fs.readFileSync(propsPath,'utf8')):{audioSrc:null};
if(inputProps.audioSrc && !fs.existsSync(path.join(root,'public',inputProps.audioSrc)))throw new Error('Configured local narration does not exist');
const serveUrl=await bundle({entryPoint:path.join(root,'src/index.tsx'),outDir:path.join(root,'.cache/bundle'),publicDir:path.join(root,'public')});
const composition=await selectComposition({serveUrl,id:'DryStockHackathonFinal',browserExecutable,inputProps});
if(mode==='stills'){
  const frames=[100,315,449,450,620,1049,1050,1320,1700,1949,1950,2140,2380,2640,2870,3100,3149,3150,3370,3650,3899,3900,4160,4500,4850,4949,4950,5050,5249];
  fs.mkdirSync(path.join(output,'qa'),{recursive:true});
  for(const frame of frames){await renderStill({serveUrl,composition,output:path.join(output,'qa',`frame-${String(frame).padStart(4,'0')}.png`),frame,inputProps,browserExecutable,scale:.5,imageFormat:'png'});}
  fs.writeFileSync(path.join(output,'qa-frames.json'),JSON.stringify(frames));
  console.log(JSON.stringify({stills:frames.length}));
}else{
  const preview=mode==='preview';
  const name=preview?'DryStock_Preview.mp4':inputProps.audioSrc?'DryStock_Final_AWS_Demo.mp4':'DryStock_Visual_Master_Pending_Narration.mp4';
  let last=-1;
  const started=Date.now();
  await renderMedia({serveUrl,composition,codec:'h264',outputLocation:path.join(output,name),inputProps,browserExecutable,
    scale:preview?.5:1,concurrency:preview?3:4,crf:preview?24:18,pixelFormat:'yuv420p',
    audioCodec:'aac',imageFormat:'jpeg',jpegQuality:preview?80:90,
    onProgress:p=>{const bucket=Math.floor(p.progress*20);if(bucket!==last){last=bucket;console.log(JSON.stringify({mode,progress_percent:bucket*5,elapsed_seconds:Math.round((Date.now()-started)/1000)}));}}});
  fs.writeFileSync(path.join(output,`${mode}-render.json`),JSON.stringify({output:name,frames:composition.durationInFrames,width:composition.width*(preview?.5:1),height:composition.height*(preview?.5:1),fps:composition.fps,audioConfigured:Boolean(inputProps.audioSrc),seconds:(Date.now()-started)/1000},null,2));
  console.log(JSON.stringify({rendered:name}));
}
