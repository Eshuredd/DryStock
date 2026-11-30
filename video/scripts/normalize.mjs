// Remotion's JPEG pipeline can retain full-range H.264 metadata. Normalize
// explicitly to the requested limited-range yuv420p while preserving timing.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const folder=path.join(root,'output');
const render=JSON.parse(fs.readFileSync(path.join(folder,'final-render.json'),'utf8'));
const input=path.join(folder,render.output);
const normalized=path.join(folder,'normalized-yuv420p.mp4');
const bin=path.join(root,'node_modules/@remotion/compositor-win32-x64-msvc');
const sourceProbe=spawnSync(path.join(bin,'ffprobe.exe'),['-v','error','-show_streams','-of','json',input],{encoding:'utf8'});
if(sourceProbe.status!==0)throw new Error(sourceProbe.stderr);
const source=JSON.parse(sourceProbe.stdout).streams.find(s=>s.codec_type==='video');
if(source.pix_fmt==='yuv420p'){console.log('Final MP4 already uses yuv420p; unchanged.');process.exit(0);}
if(source.pix_fmt!=='yuvj420p'||source.color_range!=='pc')throw new Error('Unexpected source color format; no conversion performed');
const result=spawnSync(path.join(bin,'ffmpeg.exe'),[
 '-hide_banner','-loglevel','error','-y','-i',input,
 '-map','0:v:0','-map','0:a?',
 '-vf','scale=in_range=pc:out_range=tv,format=pix_fmts=yuv420p',
 '-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p',
 '-color_range','tv','-c:a','copy','-movflags','+faststart',normalized
],{encoding:'utf8',timeout:180000});
if(result.status!==0)throw new Error(result.stderr);
const probe=spawnSync(path.join(bin,'ffprobe.exe'),['-v','error','-show_streams','-of','json',normalized],{encoding:'utf8'});
if(probe.status!==0)throw new Error(probe.stderr);
const stream=JSON.parse(probe.stdout).streams.find(s=>s.codec_type==='video');
if(stream.pix_fmt!=='yuv420p'||stream.color_range!=='tv'||Number(stream.nb_frames)!==5250)throw new Error('Normalization did not meet specification');
fs.renameSync(input,path.join(folder,'DryStock_FullRange_Render.mp4'));
fs.renameSync(normalized,input);
fs.writeFileSync(path.join(folder,'color-normalization.json'),JSON.stringify({operation:'Full-to-limited range conversion',codec:'h264',pixel_format:stream.pix_fmt,color_range:stream.color_range,frames:Number(stream.nb_frames),original_preserved:'DryStock_FullRange_Render.mp4'},null,2));
console.log('Normalized final MP4 to yuv420p; original render preserved.');
