import {loadPlaywright,launch} from '/Users/prax/.agents/skills/teacher/skills/visual-qa/scripts/pw.mjs';
import {readFile,writeFile,mkdir,readdir,stat} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname,'..'),out=join(root,'evidence/delivery-browser');await mkdir(out,{recursive:true});
const {chromium}=await loadPlaywright();const browser=await launch(chromium);const results=[];
const hash=b=>createHash('sha256').update(b).digest('hex');
const norm=s=>s.replace(/\s+/g,' ').trim();
try{for(const slug of (await readdir(join(root,'deliverables/source-pages'))).sort()){
 const dir=join(root,'deliverables/lessons',slug),manifest=JSON.parse(await readFile(join(dir,'bundle-manifest.json'),'utf8'));
 const record={lesson:slug,checks:[],screenshots:[]};const check=(name,ok,detail)=>{record.checks.push({name,ok,detail});if(!ok)throw Error(slug+': '+name+' '+(detail||''))};
 try{
  for(const name of [...manifest.formats,'lesson-data.json'])check('asset '+name,(await stat(join(dir,name))).size>0);
  check('source exact hash',manifest.sourceSha256===hash(await readFile(join(root,'deliverables/source-pages',slug,'explorer.html'))));
  check('no export warnings',manifest.warnings.length===0);
  const data=JSON.parse(await readFile(join(dir,'lesson-data.json'),'utf8'));
  for(const width of [1280,390]){
   const ctx=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});const p=await ctx.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.route(/^https?:\/\//,r=>r.abort());
   await p.goto(pathToFileURL(join(dir,'explorer.html')).href);await p.waitForFunction(()=>window.__explorable);await p.evaluate(()=>document.fonts.ready);
   check('default saving off '+width,!(await p.getByRole('checkbox',{name:'Remember progress on this device'}).isChecked()));
   const shot=join(out,`${slug}-${width}.png`);await p.locator('.xp-figure').screenshot({path:shot});record.screenshots.push(shot);
   for(let i=0;i<5;i++){await p.evaluate(k=>window.__explorable.goStep(k),i);check('explanation navigation '+width+'/'+i,!(await p.locator('.xp-step .xp-next').isDisabled()));}
   check('no horizontal scroll '+width,await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   check('no learner persistence without consent '+width,await p.evaluate(()=>Object.keys(localStorage).length===0));
   check('no page errors '+width,errors.length===0,errors);await ctx.close();
  }
  const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:900}}),n=await nojs.newPage();await n.goto(pathToFileURL(join(dir,'explorer.html')).href);const words=norm(await n.locator('body').innerText());for(const s of data.steps)check('no-JS complete step '+s.index,words.includes(norm(s.title)));check('no-JS no overflow',await n.locator('body').evaluate(e=>e.scrollWidth<=390+1));await nojs.close();
  const vctx=await browser.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'}),p=await vctx.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.route(/^https?:\/\//,r=>r.abort());
  await p.goto(pathToFileURL(join(dir,'interactive-video.html')).href);await p.waitForFunction(()=>window.__interactiveVideo?.video.readyState>=2);await p.waitForFunction(()=>document.querySelector('track').track.cues?.length>0);
  check('native captions loaded',await p.evaluate(()=>document.querySelector('track').track.cues.length>0));
  await p.evaluate(()=>{const v=window.__interactiveVideo.video;v.muted=true;v.currentTime=0});await p.locator('#play').click();await p.waitForFunction(()=>window.__interactiveVideo.video.currentTime>.15);check('actual media playhead advances',true);await p.evaluate(()=>window.__interactiveVideo.video.pause());
  await p.locator('.chapters [data-scene="1"]').click();await p.evaluate(()=>window.__interactiveVideo.video.pause());await p.waitForFunction(()=>window.__interactiveVideo.current()===1);check('chapter changes actual media',true);
  await p.locator('#explore').click();await p.waitForFunction(()=>document.querySelector('#video-status').textContent.startsWith('Exploring:'));
  const child=p.frames().find(f=>f.parentFrame());await child.waitForFunction(()=>window.__explorable);
  const expected=await p.evaluate(()=>window.__interactiveVideo.scenes[1].params);await child.waitForFunction(e=>Object.keys(e).every(k=>window.__explorable.state.params[k]===e[k]),expected,{timeout:5000});const actual=await child.evaluate(()=>window.__explorable.state.params);
  check('scene parameters reach actual explorer',Object.keys(expected).every(k=>actual[k]===expected[k]),{expected,actual});
  await p.locator('#speed').selectOption('1.5');check('speed control',await p.evaluate(()=>window.__interactiveVideo.video.playbackRate===1.5));
  check('video page errors',errors.length===0,errors);await vctx.close();record.ok=true;
 }catch(e){record.ok=false;record.error=e.message}
 results.push(record);await writeFile(join(root,'evidence/delivery-browser-results.json'),JSON.stringify(results,null,2)+'\n');console.log(slug,record.ok?'PASS':record.error);if(!record.ok)break;
 }}finally{await browser.close()}
if(results.length!==20||results.some(r=>!r.ok))process.exitCode=1;
