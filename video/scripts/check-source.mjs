import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
const video=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');const root=path.dirname(video);
const publicDir=path.join(root,'docs/hackathon/submission/public-evidence');
const manifest=JSON.parse(fs.readFileSync(path.join(publicDir,'manifest.json'),'utf8'));
const hash=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
for(const file of fs.readdirSync(path.join(video,'src/evidence'))){
 if(hash(path.join(video,'src/evidence',file))!==manifest.files_sha256[file])throw new Error('Evidence does not match curated manifest: '+file);
}
const approved=fs.readFileSync(path.join(root,'docs/hackathon/submission/video-script.md'),'utf8');
const words=[...approved.matchAll(/^“(.*?)”$/gm)].map(m=>m[1]).join(' ').replace(/\s+/g,' ').trim();
const cues=JSON.parse(fs.readFileSync(path.join(video,'src/captions.json'),'utf8'));
if(words!==cues.map(c=>c.text).join(' ').replace(/\s+/g,' ').trim())throw new Error('Captions differ from approved narration');
const text=fs.readdirSync(path.join(video,'src/evidence')).map(f=>fs.readFileSync(path.join(video,'src/evidence',f),'utf8')).join('\n');
const account=fs.readFileSync(path.join(root,'sam/Deploy-Cloud.ps1'),'utf8').match(/AccountId\s*=\s*'([0-9]{12})'/)[1];
if(text.includes(account)||text.includes('arn:aws:')||text.includes('execute-api.')||text.includes('.dkr.ecr.'))throw new Error('Sensitive infrastructure value in source data');
const changed=execFileSync('git',['diff','--name-only'],{cwd:root,encoding:'utf8'}).trim().split('\n').filter(Boolean);
if(changed.some(f=>!f.startsWith('video/')))throw new Error('Tracked frozen file changed: '+changed.join(', '));
const result={curated_source_hashes:'passed',approved_narration_and_captions_match:true,sensitive_identifier_check:'passed',
  application_and_existing_reports_unchanged:true,aws_calls_performed:false,engineering_benchmarks_performed:false,
  screenshot_review:'Historical local product screenshot visually inspected; fictional values and local origin labeled',
  narration:'Pending; installed classic desktop voices not used; no local neural model found'};
fs.writeFileSync(path.join(video,'output','source-verification.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
