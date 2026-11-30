import React, {CSSProperties} from 'react';
import {AbsoluteFill,Audio,Img,Sequence,interpolate,staticFile,useCurrentFrame} from 'remotion';
import {ANIM,C,EVENTS,FILM,FONT,M,SCENES,format} from './config';
import captions from './captions.json';

export type FilmProps={audioSrc:string|null};
const clamp=(v:number)=>Math.min(1,Math.max(0,v));
const ease=(v:number)=>1-Math.pow(1-clamp(v),3);
const enter=(f:number,delay=0)=>ease((f-delay)/ANIM.reveal);
const pos=(left:number,top:number,width?:number,height?:number):CSSProperties=>({position:'absolute',left,top,width,height});
const font=(size:number,weight=500):CSSProperties=>({fontSize:size,fontWeight:weight,letterSpacing:size>60?-2:-0.4,lineHeight:1.12});
const rule:CSSProperties={border:`1px solid ${C.line}`,background:C.paper,borderRadius:24};

const Leaf=({size=32,color=C.green}:{size?:number;color?:string})=><svg width={size} height={size} viewBox="0 0 40 40"><path d="M31 6C10 5 4 17 11 28c9 10 22 1 20-22Z" fill="none" stroke={color} strokeWidth="3"/><path d="M11 32 26 13m-9 13 9-1m-6-4 1-7" stroke={color} strokeWidth="2.5" fill="none" strokeLinecap="round"/></svg>;
const Check=({color=C.green}:{color?:string})=><svg width="26" height="26" viewBox="0 0 26 26"><circle cx="13" cy="13" r="12" fill={color} opacity=".14"/><path d="m7 13 4 4 8-9" fill="none" stroke={color} strokeWidth="2.5" strokeLinecap="round"/></svg>;
const Pill=({children,dark=false,amber=false}:{children:React.ReactNode;dark?:boolean;amber?:boolean})=><div style={{display:'inline-flex',alignItems:'center',gap:12,padding:'13px 20px',borderRadius:40,border:`1px solid ${dark?'#537363':amber?'#d2af7e':C.line}`,background:dark?'#244638':amber?C.amberLight:C.light,color:dark?C.mint:amber?C.amber:C.green,fontSize:24,fontWeight:650,letterSpacing:0.4}}>{children}</div>;
const Reveal=({frame,delay=0,children,style={}}:{frame:number;delay?:number;children:React.ReactNode;style?:CSSProperties})=>{const p=enter(frame,delay);return <div style={{...style,opacity:p,transform:`translateY(${(1-p)*24}px)`}}>{children}</div>};
const Heading=({eyebrow,title,sub,dark=false}:{eyebrow:string;title:string;sub?:string;dark?:boolean})=><div style={pos(100,155,1700)}><div style={{fontSize:23,letterSpacing:3,fontWeight:700,color:dark?C.mint:C.green,textTransform:'uppercase',marginBottom:16}}>{eyebrow}</div><div style={{...font(68,650),color:dark?C.cream:C.ink}}>{title}</div>{sub&&<div style={{fontSize:29,color:dark?'#c1d0c5':C.muted,marginTop:17,lineHeight:1.35}}>{sub}</div>}</div>;
const Source=({children,dark=false}:{children:React.ReactNode;dark?:boolean})=><div style={{...pos(102,850,1716),fontSize:25,color:dark?'#c1d0c5':C.muted,lineHeight:1.25}}>{children}</div>;

function Frame({index,children,dark=false}:{index:number;children:React.ReactNode;dark?:boolean}){
 const f=useCurrentFrame();
 const fade=Math.min(1,f/ANIM.transition);
 return <AbsoluteFill style={{background:dark?C.dark:C.cream,color:dark?C.cream:C.ink,opacity:Math.max(0,fade)}}>
   <div style={{...pos(100,53),display:'flex',alignItems:'center',gap:12,...font(34,750)}}><Leaf color={dark?C.mint:C.green}/><span>DryStock<span style={{color:dark?C.mint:C.green}}>.</span></span></div>
   <div style={{...pos(355,64),fontSize:20,letterSpacing:1.5,color:dark?'#a9beaf':C.muted}}>LET THE AGENT REVIEW YOU</div>
   <div style={{position:'absolute',right:100,top:53}}><Pill dark={dark}>{SCENES[index].scope}</Pill></div>
   {children}
 </AbsoluteFill>
}

function DataFlow({from,to,frame,delay=0,color=C.green}:{from:[number,number];to:[number,number];frame:number;delay?:number;color?:string}){
 const t=((Math.max(0,frame-delay))%110)/110;const p=ease((frame-delay)/30); const mid=(from[0]+to[0])/2;
 const x=(1-t)**3*from[0]+3*(1-t)**2*t*mid+3*(1-t)*t*t*mid+t**3*to[0];
 const y=(1-t)**3*from[1]+3*(1-t)**2*t*from[1]+3*(1-t)*t*t*to[1]+t**3*to[1];
 return <g opacity={p}><path d={`M${from[0]} ${from[1]} C${mid} ${from[1]},${mid} ${to[1]},${to[0]} ${to[1]}`} fill="none" stroke={color} strokeWidth="3" opacity=".35"/><circle cx={x} cy={y} r="7" fill={color}/></g>
}
function Node({x,y,w=270,title,detail,active=false,dark=false}:{x:number;y:number;w?:number;title:string;detail:string;active?:boolean;dark?:boolean}){
 return <div style={{...pos(x,y,w,116),background:active?C.green:dark?'#234638':C.paper,border:`1.5px solid ${active?C.green:dark?'#5c7d69':C.line}`,borderRadius:20,padding:'24px 26px',boxSizing:'border-box',boxShadow:'0 12px 28px #102d2208'}}><div style={{...font(30,650),color:active||dark?C.cream:C.ink}}>{title}</div><div style={{fontSize:23,color:active||dark?'#cfdfd1':C.muted,marginTop:10}}>{detail}</div></div>
}

function YardIllustration({f}:{f:number}){
 const drive=interpolate(f,[15,150],[0,210],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
 return <svg style={pos(850,235,1000,610)} viewBox="0 0 1000 610">
   <defs><pattern id="yardgrid" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M50 0H0V50" stroke="#47715b" strokeWidth="1" fill="none"/></pattern></defs>
   <rect x="50" y="70" width="850" height="470" rx="30" fill="#214636"/>
   <rect x="50" y="70" width="850" height="470" rx="30" fill="url(#yardgrid)" opacity=".45"/>
   <path d="M100 130H840M180 130V490M100 430H840" stroke="#b8c7ad" strokeWidth="3" strokeDasharray="10 13" opacity=".3"/>
   <g transform="translate(580 90)"><path d="M0 75 125 8 260 75V220H0Z" fill="#aec6a0"/><path d="M0 75 125 8 260 75" stroke="#d6e5c6" strokeWidth="12" fill="none"/><path d="M55 220V110H205V220" fill="#45694b"/><text x="130" y="265" textAnchor="middle" fill="#e7eddf" fontSize="25">Covered storage</text></g>
   {['PAPER','BALES','ROLLS'].map((name,i)=><g key={name} transform={`translate(${245+i*108} ${235+(i%2)*85})`}><rect x="0" y="0" width="88" height="78" rx="8" fill={i===1?'#d2a15c':'#d3d9b7'}/><path d="M8 20H80M8 38H80M8 56H80" stroke="#284d36" opacity=".25" strokeWidth="3"/><text x="44" y="104" textAnchor="middle" fill="#dfead5" fontSize="21">{name}</text></g>)}
   <g transform={`translate(${150+drive} 440)`}><rect x="0" y="0" width="73" height="45" rx="7" fill="#e0b16a"/><rect x="24" y="-30" width="30" height="30" rx="3" fill="none" stroke="#e0b16a" strokeWidth="5"/><path d="M80-32V47H111" stroke="#e0b16a" strokeWidth="7" fill="none"/><circle cx="16" cy="47" r="11" fill="#10291f"/><circle cx="61" cy="47" r="11" fill="#10291f"/></g>
   {[0,1,2].map(i=><g key={i} transform={`translate(${100+i*35} ${200+Math.sin(f/35+i)*7})`}><circle cy="-12" r="10" fill="#d5e4cc"/><path d="M0 1V30M-15 13H15M0 30-11 47M0 30 11 47" stroke="#d5e4cc" strokeWidth="7" strokeLinecap="round"/></g>)}
   <g transform={`translate(${660-f/25} 0)`}><path d="M-55 60c-10-42 48-65 70-30 20-48 90-29 88 13 47 1 47 59 4 59H-55c-47 0-42-42 0-42" fill="#bdc7b3" opacity=".8"/>{[0,1,2,3].map(i=><path key={i} d={`M${-30+i*33} 118l-13 24`} stroke="#abc8b7" strokeWidth="5" opacity={.3+.5*((f/40+i)%1)}/>)}</g>
 </svg>
}

function YardProblem(){const f=useCurrentFrame();const product=enter(f,205);
 return <Frame index={0} dark>
   <div style={pos(100,207,735)}><Reveal frame={f}><div style={{fontSize:25,letterSpacing:3,color:C.mint,marginBottom:28}}>MATERIALS. PEOPLE. A DEADLINE.</div><div style={{...font(100,650),letterSpacing:-4}}>A plan before<br/>the rain.</div></Reveal>
   <Reveal frame={f} delay={40}><div style={{fontSize:34,lineHeight:1.4,color:'#c6d5c9',marginTop:30,width:630}}>Choose what to cover or relocate.<br/>Schedule scarce crews and equipment.</div></Reveal>
   <div style={{display:'flex',gap:13,marginTop:45}}>{['Generate','Validate','Approve'].map((v,i)=><Reveal key={v} frame={f} delay={80+i*20}><Pill dark>{v}</Pill></Reveal>)}</div>
   </div>
   <div style={{opacity:1-product}}><YardIllustration f={f}/></div>
   <div style={{...pos(855,222,965,610),opacity:product,transform:`perspective(1600px) rotateY(${-6+product*3}deg) rotateZ(-1deg) translateX(${(1-product)*100}px)`,borderRadius:22,overflow:'hidden',border:'8px solid #53725d',boxShadow:'0 30px 80px #0004'}}><Img src={staticFile('assets/product.jpg')} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:'top'}}/></div>
   <Source dark>{f<205?'Fictional yard illustration • no live request or workload simulation':'Saved local product screenshot • fictional inputs • not live AWS footage'}<span style={{float:'right'}}>Voiceover pending • approved narration captioned</span></Source>
 </Frame>}

function OfficialReview(){const f=useCurrentFrame();const review=enter(f,120);
 return <Frame index={1}><Heading eyebrow="AWS AGENT TOOLKIT" title="Review the whole workflow" sub="An existing application. An official six-pillar review."/>
   <svg style={pos(0,0,1920,1080)}><DataFlow from={[365,493]} to={[520,493]} frame={f}/><DataFlow from={[790,493]} to={[935,493]} frame={f} delay={25}/><DataFlow from={[1205,493]} to={[1355,493]} frame={f} delay={50}/><DataFlow from={[365,493]} to={[520,702]} frame={f} delay={65}/></svg>
   <Node x={100} y={435} title="Browser" detail="Yard workflow"/><Node x={520} y={435} title="API Gateway" detail="Session requests"/><Node x={935} y={435} title="Lambda" detail="Plan + validate" active/><Node x={1355} y={435} w={440} title="DynamoDB" detail="State, history, quota, lease"/>
   <Node x={520} y={645} w={430} title="CloudFront → S3" detail="Static product frontend"/>
   <div style={{...pos(960,610,835,160),...rule,padding:'25px 30px',boxSizing:'border-box',opacity:review,transform:`translateY(${(1-review)*24}px)`}}><div style={{display:'flex',alignItems:'baseline',gap:25}}><span style={{...font(64,750),color:C.green}}>{M.reviewed}</span><span style={{fontSize:28}}>best practices reviewed</span><span style={{...font(58,750),marginLeft:20}}>{M.findings}</span><span style={{fontSize:28}}>findings</span></div><div style={{fontSize:26,color:C.muted,marginTop:13}}>Selected: repeated writes of large planning payloads</div></div>
   <div style={{...pos(1150,337,650),opacity:enter(f,360),fontSize:26,color:C.amber,fontWeight:650}}>↑ Frequent control writes touched large items</div>
   <Source>Source: curated review provenance • architecture schematic • counts describe coverage, not certification</Source>
 </Frame>}

function Record({x,y,title,lines,accent=false,w=330}:{x:number;y:number;title:string;lines:string[];accent?:boolean;w?:number}){
 return <div style={{...pos(x,y,w),minHeight:200,borderRadius:23,border:`2px solid ${accent?C.green:C.line}`,background:accent?C.light:C.paper,padding:27,boxSizing:'border-box',boxShadow:'0 15px 35px #21352b08'}}><div style={{...font(35,750),color:accent?C.green:C.ink,marginBottom:20}}>{title}</div>{lines.map(l=><div key={l} style={{fontSize:26,lineHeight:1.45,color:C.muted}}>{l}</div>)}</div>
}
function PersistenceSplit(){const f=useCurrentFrame();const split=enter(f,235); const safe=enter(f,600);
 return <Frame index={2}><Heading eyebrow="ONE EXISTING TABLE" title={f<235?'One large record, many reasons to write':'Separate what changes'} sub={f<235?'Control updates and immutable results shared the same persistence path.':'Small control writes. One result payload. The same API contract.'}/>
   <div style={{opacity:1-split}}><Record x={220} y={400} w={680} title="STATE" lines={['Scenario + current full result','Request / compute counters + lease','Revision + recent audit events']}/><Record x={1060} y={400} w={610} title="PLAN history" lines={['Full planning payload copied again','Lifecycle changes repeated that work']}/><div style={{...pos(220,710),fontSize:30,color:C.amber}}>Illustration: repeated full-item work, not a new benchmark trace</div></div>
   <div style={{opacity:split,transform:`translateY(${(1-split)*25}px)`}}>
    <svg style={pos(0,0,1920,1080)}><DataFlow from={[870,460]} to={[1190,550]} frame={f} delay={260}/><DataFlow from={[870,710]} to={[1190,550]} frame={f} delay={300}/><DataFlow from={[540,460]} to={[430,550]} frame={f} delay={330}/><rect x="80" y="350" width="1730" height="480" rx="30" stroke={C.green} strokeWidth="2" fill="none" strokeDasharray="10 9" opacity={safe*.6}/></svg>
    <Record x={115} y={435} w={315} title="META" accent lines={['Counters + owned lease','Expiry + state version']}/>
    <Record x={540} y={375} w={330} title="STATE" lines={['Mutable scenario/events','Lifecycle + pointer']}/>
    <Record x={540} y={620} w={330} title="PLAN" lines={['Compact history','Lifecycle + pointer']}/>
    <Record x={1190} y={435} w={560} title="RESULT" accent lines={['Validated plan + three baselines','Original scenario + execution','Immutable payload, published once']}/>
    <div style={{...pos(1000,716,750),display:'flex',gap:16,opacity:safe}}><Pill><Check/>Atomic transaction</Pill><Pill>v1 + v2</Pill></div>
   </div>
   <Source>Revision CAS • owned/unexpired leases • quotas • expiry • independent validation • hydrated responses</Source>
 </Frame>}

function Counter({value,frame,decimals=0,delay=0}:{value:number;frame:number;decimals?:number;delay?:number}){return <>{format(value*enter(frame,delay),decimals)}</>}
function CompareBar({title,before,after,frame,unit='modeled WU'}:{title:string;before:number;after:number;frame:number;unit?:string}){
 const p=enter(frame,20); const width=810;
 return <div style={pos(110,360,950)}><div style={{fontSize:28,color:C.muted,marginBottom:30}}>{title}</div>
   {[['Before',before,C.muted],['After',after,C.green]].map(([label,value,color],i)=><div key={label} style={{marginBottom:38}}><div style={{display:'flex',justifyContent:'space-between',width:width,fontSize:30,marginBottom:13}}><span>{label}</span><strong>{format(value as number)} <span style={{fontSize:23,fontWeight:500}}>{unit}</span></strong></div><div style={{height:62,width:width,background:'#e6eae1',borderRadius:9}}><div style={{height:'100%',width:width*(value as number)/before*p,background:color as string,borderRadius:9}}/></div></div>)}
 </div>
}
function Tradeoff({x,label,before,after,detail}:{x:number;label:string;before:string;after:string;detail:string}){return <div style={{...pos(x,385,545,350),...rule,padding:36,boxSizing:'border-box'}}><div style={{fontSize:29,color:C.muted,marginBottom:35}}>{label}</div><div style={{...font(55,650),whiteSpace:'nowrap'}}>{before} <span style={{color:C.amber}}>→ {after}</span></div><div style={{fontSize:28,color:C.amber,lineHeight:1.4,marginTop:34}}>{detail}</div></div>}
function ModeledImpact(){const f=useCurrentFrame(); const s=f/30;
 return <Frame index={3}><Heading eyebrow="IDENTICAL LOCAL SAMPLE WORKFLOW" title={s>=28?'The trade-offs stay visible':'Less repeated write work'} sub={s>=28?'Hydration costs more calls; reduced writes do not imply universal speed.':'DynamoDB capacity accounting from saved local item / operation traces.'}/>
  {s<13?<><CompareBar title={`Whole ${M.workflowRequests}-request sample workflow`} before={M.wuBefore} after={M.wuAfter} frame={f}/><div style={{...pos(1100,350,750),color:C.green}}><div style={{...font(176,750),letterSpacing:-9}}><Counter value={M.reduction} frame={f} decimals={2}/>%</div><div style={{fontSize:38,marginTop:25}}>fewer modeled write units</div><div style={{fontSize:27,color:C.muted,marginTop:20}}>Local result • not AWS consumed capacity</div></div></>:
   s<22?<><CompareBar title="Generated-state GET: quota counter write" before={M.getBefore} after={M.getAfter} frame={f-390}/><div style={{...pos(1160,350),color:C.green}}><div style={{...font(180,750)}}>{M.getReduction}%</div><div style={{fontSize:34,marginTop:18}}>fewer counter-write units</div><div style={{fontSize:32,color:C.muted,marginTop:35}}>Read units: {M.getReadBefore} → {M.getReadAfter}</div><div style={{fontSize:27,color:C.muted,marginTop:17}}>The GET still charges a quota write.</div></div></>:
   s<28?<><div style={{...pos(120,400,1680),display:'flex',gap:40}}>{[[M.workflows,'successful workflows'],[M.requests,'successful local requests']].map(([n,label])=><div key={label} style={{flex:1,...rule,padding:45}}><div style={{...font(120,750),color:C.green}}>{format(n as number)}</div><div style={{fontSize:35,marginTop:15}}>{label}</div></div>)}</div><div style={{...pos(125,735),fontSize:32,color:C.muted}}>Equal normalized responses • {M.cohorts} cohorts • saved valid solver outputs</div></>:
   <><Tradeoff x={100} label="Storage API calls" before={format(M.callsBefore)} after={format(M.callsAfter)} detail="More hydration round trips"/><Tradeoff x={688} label="Local Moto median" before={format(M.latencyBefore,2)} after={format(M.latencyAfter,2)} detail={`Milliseconds · ${format(M.latencyIncrease,2)}% slower`}/><Tradeoff x={1276} label="Small-custom read units" before={format(M.smallReadBefore)} after={format(M.smallReadAfter)} detail={`${format(M.smallReadIncrease,2)}% more modeled reads`}/></>}
  <Source>LOCAL MODELED CAPACITY • No production-capacity or bill-saving claim • Source: curated benchmark data</Source>
 </Frame>}

function RecoveryAndTests(){const f=useCurrentFrame();const later=f>300;
 return <Frame index={4}><Heading eyebrow="A SEPARATE INITIALIZATION PROBLEM" title="Recover, then verify" sub="Historical evidence predates the persistence change. Stop, preserve rollback, investigate."/>
  <div style={{...pos(105,354,1710),display:'flex',gap:14}}>{['Init timeout','Compatible rollback','Local lazy imports','Compatibility first','Candidate gate'].map((v,i)=><Reveal key={v} frame={f} delay={i*35} style={{flex:1}}><div style={{...rule,padding:'25px 19px',fontSize:27,fontWeight:650,borderTop:`4px solid ${i<2?C.amber:C.green}`,height:105,boxSizing:'border-box'}}>{v}</div></Reveal>)}</div>
  {!later?<><div style={pos(110,520,1000)}><div style={{fontSize:28,color:C.muted}}>Local candidate module initialization</div><div style={{...font(93,700),marginTop:25}}>{format(M.initBefore,2)} <span style={{color:C.green}}>→ {format(M.initAfter,2)}</span><span style={{fontSize:30}}> ms</span></div><div style={{fontSize:30,color:C.amber,marginTop:30}}>First compute: {format(M.firstBefore,2)} → {format(M.firstAfter,2)} ms</div></div><div style={{...pos(1250,510),color:C.green}}><div style={{...font(135,750)}}>≈{format(M.initReduction,1)}%</div><div style={{fontSize:31,marginTop:15}}>lower local module startup</div></div></>:
   <div style={{...pos(110,510,1700),display:'flex',gap:40}}>{[[M.backend,'backend tests passed',`${M.skips} existing skips per image`],[M.frontend,'frontend tests passed','Saved run · application unchanged']].map(([value,label,note])=><div key={label} style={{...rule,flex:1,padding:'32px 42px'}}><div style={{display:'flex',alignItems:'center',gap:30}}><span style={{...font(108,750),color:C.green}}>{value}</span><span style={{fontSize:34,lineHeight:1.3}}>{label}</span></div><div style={{fontSize:27,color:C.muted,marginTop:14}}>{note}</div></div>)}</div>}
  <Source>Import work is deferred into first computation • local timing is not proven AWS cold-start reliability</Source>
 </Frame>}

function LiveProof(){const f=useCurrentFrame();
 return <Frame index={5} dark><Heading dark eyebrow="SAVED AWS EVIDENCE REPLAY" title="From release to proof" sub="Actual final-phase responses, replayed in order. No requests are being made."/>
   <div style={{...pos(110,360,840)}}>{EVENTS.map((event,i)=>{const active=f>25+i*70;const route=event.route.endsWith('/approve')?'…/approve':event.route.endsWith('/complete')?'…/complete':event.route;return <div key={event.label} style={{display:'flex',alignItems:'center',height:65,gap:18,opacity:active?1:.26,borderBottom:'1px solid #41604e'}}><Check color={active?C.mint:'#7c9585'}/><span style={{fontSize:29,width:305}}>{event.title}</span><span style={{fontSize:22,color:'#b5c8bb',fontFamily:'Consolas, monospace',width:245}}>{event.method} {route}</span><span style={{fontSize:28,color:C.mint,fontWeight:700}}>{active?event.status:'—'}</span></div>})}</div>
   <div style={pos(1040,355,755)}><div style={{fontSize:27,color:'#c2d2c6'}}>First approved optimization request</div><div style={{...font(160,700),color:C.mint,marginTop:14}}>{format(M.apiSeconds,2)}<span style={{fontSize:60,marginLeft:14}}>s</span></div><div style={{fontSize:30,marginTop:6}}>Client API end to end</div><div style={{fontSize:28,color:'#c2d2c6',marginTop:16}}>Solver-reported: {format(M.solverSeconds,3)} s</div><div style={{display:'flex',gap:16,marginTop:22}}><Pill dark><Check color={C.mint}/>{M.preserved} identities preserved</Pill></div><div style={{fontSize:26,color:'#c2d2c6',marginTop:12,lineHeight:1.4}}>Plan + three baselines independently valid<br/>v1 continuation + fresh v2 workflow passed</div></div>
   <div style={{...pos(112,770,840),fontSize:27,color:C.mint}}>{M.phaseRequests} requests · {M.phaseSessions} fresh session · {M.phaseComputations} computation<div style={{fontSize:24,marginTop:10}}>{M.errors} observed HTTP errors · {M.throttles} observed HTTP throttles</div></div>
   <Source dark>Single bounded workflow • routes abbreviated • SDK-internal retries unmeasured</Source>
 </Frame>}

function Close(){const f=useCurrentFrame(); return <Frame index={6} dark>
  <div style={pos(105,235,1050)}><Reveal frame={f}><div style={{...font(115,650),letterSpacing:-4}}>Deployed.<br/>Validated.<br/><span style={{color:C.mint}}>Frozen.</span></div></Reveal></div>
  <div style={pos(1170,310,590)}><Leaf size={130} color={C.mint}/><div style={{...font(70,750),marginTop:30}}>DryStock.</div><div style={{fontSize:30,color:'#c2d2c6',lineHeight:1.5,marginTop:25}}>Code, evidence and trade-offs<br/>linked in the submission.</div><div style={{fontSize:27,color:C.mint,marginTop:30}}>github.com/Eshuredd/DryStock</div></div>
  <Source dark>Actual AWS capacity savings unmeasured • voiceover pending • complete captioned visual master</Source>
 </Frame>}

const COMPONENTS=[YardProblem,OfficialReview,PersistenceSplit,ModeledImpact,RecoveryAndTests,LiveProof,Close];
function Captions(){const f=useCurrentFrame();const cue=captions.find(c=>f/FILM.fps>=c.start && f/FILM.fps<c.end);
 return <div style={{...pos(100,910,1720,133),borderRadius:18,background:'#10271ff2',display:'flex',alignItems:'center',justifyContent:'center',padding:'18px 45px',boxSizing:'border-box',border:'1px solid #658473',color:'#fff',fontSize:34,fontWeight:500,lineHeight:1.3,textAlign:'center'}}>{cue?.text??''}</div>}
export const Film:React.FC<FilmProps>=({audioSrc})=>{const frame=useCurrentFrame();return <AbsoluteFill style={{fontFamily:FONT,background:C.dark}}>
 {SCENES.map((scene,i)=>{const Scene=COMPONENTS[i];return <Sequence key={scene.id} from={scene.start} durationInFrames={scene.end-scene.start+(i<SCENES.length-1?ANIM.transition:0)} name={scene.id}><Scene/></Sequence>})}
 <Captions/>
 <div style={{...pos(0,1074,1920,6),background:'#9bb79a'}}><div style={{height:6,width:1920*clamp(frame/(FILM.frames-1)),background:'#2e7b51'}}/></div>
 {audioSrc?<Audio src={staticFile(audioSrc)}/>:null}
 </AbsoluteFill>};
