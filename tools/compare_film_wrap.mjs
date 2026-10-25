import {loadPlaywright,launch} from '/Users/prax/.agents/skills/teacher/skills/visual-qa/scripts/pw.mjs';
import {readdir,mkdir,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname,'..'), dest=join(root,'evidence/film-wrap-comparison');await mkdir(dest,{recursive:true});
const {chromium}=await loadPlaywright();const browser=await launch(chromium);const ctx=await browser.newContext({viewport:{width:1280,height:720},colorScheme:'light',reducedMotion:'no-preference'});
const result=[];
try{for(const slug of (await readdir(join(root,'deliverables/source-pages'))).sort()){
 const pages=[];
 for(const rel of ['evidence/pre-wrap-source-pages','deliverables/source-pages']){const p=await ctx.newPage();await p.route(/^https?:\/\//,r=>r.abort());await p.goto(pathToFileURL(join(root,rel,slug,'explorer.html')).href+'?film-export');await p.waitForFunction(()=>window.__filmExport);await p.evaluate(()=>document.fonts.ready);pages.push(p)}
 const counts=await Promise.all(pages.map(p=>p.evaluate(()=>window.__filmExport.scenes.length)));if(counts[0]!==counts[1])throw Error('scene count changed '+slug);
 const different=[];
 for(let i=0;i<counts[0];i++){
  const buffers=[];for(const p of pages){await p.evaluate(j=>window.__filmExport.frame(j,1,1,1),i);buffers.push(await p.locator('.xp-ex-fig').screenshot())}
  if(createHash('sha256').update(buffers[0]).digest('hex')!==createHash('sha256').update(buffers[1]).digest('hex')){different.push(i);await writeFile(join(dest,`${slug}-${i}-before.png`),buffers[0]);await writeFile(join(dest,`${slug}-${i}-after.png`),buffers[1])}
 }
 result.push({lesson:slug,scenes:counts[0],differentWideScenes:different,needsVideoRerender:different.length>0});for(const p of pages)await p.close();
 console.log(slug,different.length?'rerender':'pixel-identical');
 }}finally{await browser.close()}
await writeFile(join(root,'evidence/film-wrap-comparison.json'),JSON.stringify(result,null,2)+'\n');
