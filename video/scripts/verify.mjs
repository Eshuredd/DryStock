import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const output=path.join(root,'output');
const name=fs.existsSync(path.join(output,'DryStock_Final_AWS_Demo.mp4'))?'DryStock_Final_AWS_Demo.mp4':'DryStock_Visual_Master_Pending_Narration.mp4';
const target=path.join(output,name);const bin=path.join(root,'node_modules/@remotion/compositor-win32-x64-msvc');
const probe=spawnSync(path.join(bin,'ffprobe.exe'),['-v','error','-show_streams','-show_format','-of','json',target],{encoding:'utf8'});
if(probe.status!==0)throw new Error(probe.stderr);
const metadata=JSON.parse(probe.stdout);const video=metadata.streams.find(s=>s.codec_type==='video');const audio=metadata.streams.filter(s=>s.codec_type==='audio');
if(video.width!==1920||video.height!==1080||video.codec_name!=='h264'||video.pix_fmt!=='yuv420p'||video.avg_frame_rate!=='30/1'||Number(metadata.format.duration)>180||Number(video.nb_frames)!==5250)throw new Error('Final media does not meet required specification');
// This minimal bundled FFmpeg omits wrapped_avframe, the null muxer's default
// encoder. Explicitly use its available encoder and discard output after decode.
const decode=spawnSync(path.join(bin,'ffmpeg.exe'),['-v','error','-xerror','-i',target,'-an','-c:v','libx264','-preset','ultrafast','-crf','51','-progress','pipe:1','-f','null','-'],{encoding:'utf8',timeout:180000});
if(decode.status!==0||decode.stderr.trim())throw new Error('Decode verification failed: '+decode.stderr);
const decodedFrames=[...decode.stdout.matchAll(/^frame=(\d+)/gm)].map(m=>Number(m[1])).at(-1);
if(decodedFrames!==5250)throw new Error('Whole-file decode did not reach all 5250 frames');
const claims=JSON.parse(fs.readFileSync(path.join(root,'src/evidence/claims.json'),'utf8'));
const live=JSON.parse(fs.readFileSync(path.join(root,'src/evidence/live-functional-results.json'),'utf8'));
if(claims.local_sample_workflow_modeled_wu_reduction_percent!==72.03||claims.local_generated_state_get_modeled_write_reduction_percent!==95||claims.local_generated_state_get_modeled_read_units_before!==5||claims.local_generated_state_get_modeled_read_units_after!==5||Number((live.first_approved_computation_api_elapsed_ms/1000).toFixed(2))!==3.64)throw new Error('Evidence metrics changed');
const captions=JSON.parse(fs.readFileSync(path.join(root,'src/captions.json'),'utf8'));
if(!captions.every((cue,i)=>cue.start<cue.end&&cue.end<=175&&(i===0||captions[i-1].end<=cue.start)))throw new Error('Caption overlap or bounds error');
const provenance=JSON.parse(fs.readFileSync(path.join(output,'evidence-provenance.json'),'utf8'));
for(const [file,digest] of Object.entries(provenance)){
 if(file==='product.jpg')continue;
 const hash=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,'src/evidence',file))).digest('hex');
 if(hash!==digest)throw new Error('Evidence hash mismatch: '+file);
}
const result={file:name,duration_seconds:Number(metadata.format.duration),width:video.width,height:video.height,fps:video.avg_frame_rate,
 video_codec:video.codec_name,pixel_format:video.pix_fmt,frames:Number(video.nb_frames),audio_streams:audio.map(a=>({codec:a.codec_name,duration:a.duration})),
 narration_status:JSON.parse(fs.readFileSync(path.join(output,'final-render.json'),'utf8')).audioConfigured?'Configured local narration track present':'Voiceover pending; captioned visual master',
 full_file_decode:'passed',decoded_frames:decodedFrames,evidence_hashes_and_metrics:'passed',caption_cues:captions.length,caption_bounds_and_order:'passed',
 sha256:crypto.createHash('sha256').update(fs.readFileSync(target)).digest('hex')};
fs.writeFileSync(path.join(output,'media-verification.json'),JSON.stringify(result,null,2));
console.log(JSON.stringify(result));
