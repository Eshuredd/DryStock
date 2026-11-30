"""Saved evidence/captions only. No application imports, benchmarks or network."""
import hashlib
import json
import re
import shutil
from pathlib import Path

VIDEO=Path(__file__).resolve().parents[1]
ROOT=VIDEO.parent
SUB=ROOT/'docs/hackathon/submission'
SOURCE=SUB/'public-evidence'
OUT=VIDEO/'output'

def main():
    OUT.mkdir(exist_ok=True)
    target=VIDEO/'src/evidence'; target.mkdir(parents=True,exist_ok=True)
    names=['claims.json','local-benchmark.json','local-initialization.json','regression-results.json',
        'review-provenance.json','live-functional-results.json','live-request-ledger.json']
    provenance={}
    for name in names:
        data=(SOURCE/name).read_bytes()
        json.loads(data)
        provenance[name]=hashlib.sha256(data).hexdigest()
        (target/name).write_bytes(data)
    text=(SUB/'video-script.md').read_text(encoding='utf-8')
    narration=re.findall(r'^“(.*?)”$',text,re.M)
    assert len(narration)==7
    bounds=[0,15,35,65,105,130,165,175]
    titles=['The problem','Official review','Persistence split','Modeled impact','Recovery and tests','Saved AWS proof','The entry']
    cues=[]
    for scene,words in enumerate(narration):
        chunks=re.findall(r'[^.!?]+[.!?](?:\s|$)|[^.!?]+$',words)
        # Sentence punctuation includes decimal points: chunk by words instead,
        # preferring sentence boundaries without breaking numeric tokens.
        tokens=words.split(); groups=[]; pending=[]
        for token in tokens:
            pending.append(token)
            if len(pending)>=8 and (token.endswith(('.',':',';')) or len(pending)>=13):
                groups.append(' '.join(pending)); pending=[]
        if pending:
            if groups and len(pending)<4: groups[-1]+=' '+' '.join(pending)
            else: groups.append(' '.join(pending))
        total=sum(len(g.split()) for g in groups)
        cursor=bounds[scene]+0.25
        available=bounds[scene+1]-bounds[scene]-0.5
        for group in groups:
            duration=available*len(group.split())/total
            cues.append({'start':round(cursor,3),'end':round(cursor+duration,3),'text':group,'scene':scene})
            cursor+=duration
    (VIDEO/'src/captions.json').write_text(json.dumps(cues,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    def srt_time(seconds):
        ms=round(seconds*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
        return f'{h:02}:{m:02}:{s:02},{ms:03}'
    srt='\n\n'.join(f"{i+1}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{c['text']}" for i,c in enumerate(cues))+'\n'
    (OUT/'DryStock_Captions.srt').write_text(srt,encoding='utf-8')
    script='# DryStock timed narration — voiceover pending\n\nNo suitable natural local TTS was available. Classic installed Windows voices were not used.\n\n'
    for i,line in enumerate(narration): script+=f'## {bounds[i]:03}–{bounds[i+1]:03} seconds — {titles[i]}\n\n{line}\n\n'
    script+='## Caption timing\n\n| In | Out | Text |\n|---|---|---|\n'
    for cue in cues: script+=f"| {srt_time(cue['start'])} | {srt_time(cue['end'])} | {cue['text']} |\n"
    (OUT/'DryStock_Narration_Script.md').write_text(script,encoding='utf-8')
    assets=VIDEO/'public/assets'; assets.mkdir(parents=True,exist_ok=True)
    approved=ROOT/'artifacts/drystock-dashboard.jpg'
    shutil.copyfile(approved,assets/'product.jpg')
    provenance['product.jpg']={'original':'artifacts/drystock-dashboard.jpg','sha256':hashlib.sha256(approved.read_bytes()).hexdigest(),
        'inspection':'Visually reviewed: fictional local product view; no visible accounts, ARNs, endpoints, tokens or credentials. Labeled saved local screenshot.'}
    (OUT/'evidence-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'saved_sources':len(names),'caption_cues':len(cues),'scenes':7,'seconds':175,'narration':'pending; no local natural-quality TTS'}))

if __name__=='__main__': main()
