import path from 'node:path';
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import {openBrowser,selectComposition,renderStill} from '@remotion/renderer';
import {bundle} from '@remotion/bundler';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const browserExecutable='C:/Program Files/Google/Chrome/Application/chrome.exe';
const serveUrl=process.argv.includes('--current')?await bundle({entryPoint:path.join(root,'src/index.tsx'),outDir:path.join(root,'.cache/qa-bundle'),publicDir:path.join(root,'public')}):path.join(root,'.cache/bundle');
const puppeteerInstance=await openBrowser('chrome',{browserExecutable});
const composition=await selectComposition({serveUrl,id:'DryStockHackathonFinal',puppeteerInstance});
const folder=path.join(root,'output','design-qa');fs.mkdirSync(folder,{recursive:true});
try{for(const frame of [315,620,1700,2140,2870,3650,4500,5050]){
 await renderStill({serveUrl,composition,puppeteerInstance,output:path.join(folder,`${frame}.png`),frame,scale:.5,imageFormat:'png'});
 console.log(JSON.stringify({frame}));
}}finally{await puppeteerInstance.close({silent:true});}
