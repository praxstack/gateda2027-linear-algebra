import {loadPlaywright,launch} from '/Users/prax/.agents/skills/teacher/skills/visual-qa/scripts/pw.mjs';
import {readFile,writeFile,mkdir,copyFile,mkdtemp} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';

const root=resolve(import.meta.dirname,'..');
const receipts=JSON.parse(await readFile(join(root,'evidence/embedded-html-build.json'),'utf8'));
const pilot=process.argv.includes('--pilot'), records=[],out=join(root,'evidence/embedded-html');await mkdir(out,{recursive:true});
const {chromium}=await loadPlaywright(), browser=await launch(chromium);
const hash=b=>createHash('sha256').update(b).digest('hex');
try{for(const receipt of (pilot?receipts.slice(0,1):receipts)){
 const record={lesson:receipt.lesson,file:receipt.file,checks:[]};
 const check=(name,ok,detail)=>{record.checks.push({name,ok,detail});if(!ok)throw new Error(name+' '+JSON.stringify(detail??''))};
 try{
  const source=await readFile(join(root,receipt.file),'utf8');
  check('exact HTML build hash',hash(source)===receipt.sha256);
  for(const [type,expected] of [['video/mp4',receipt.embeddedVideoSha256],['text/vtt',receipt.embeddedCaptionsSha256]]){
   const match=source.match(new RegExp('src="data:'+type+';base64,([A-Za-z0-9+/=]+)"'));
   check('embedded original '+type,Boolean(match)&&hash(Buffer.from(match[1],'base64'))===expected);
  }
  const isolated=await mkdtemp(join(tmpdir(),'gate-html-'));
  const filename=join(isolated,'lesson.html');await copyFile(join(root,receipt.file),filename);
  record.isolatedDirectory=isolated;
  for(const width of [1280,390]){
   const ctx=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'}),page=await ctx.newPage(),errors=[],resources=[];
   page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.isNavigationRequest()&&!/^(data:|blob:)/.test(r.url()))resources.push(r.url())});await page.route(/^https?:\/\//,r=>r.abort());
   await page.goto(pathToFileURL(filename).href);await page.waitForFunction(()=>window.__explorable&&window.__htmlLesson);
   check('saving defaults off '+width,!(await page.getByRole('checkbox',{name:'Remember progress on this device'}).isChecked()));
   check('all model checks '+width,await page.evaluate(()=>window.__explorable.check().every(c=>c.ok)));
   check('full explanation has five steps '+width,await page.locator('#complete-explanation .lesson-step').count()===5);
   await page.getByRole('tab',{name:'Film',exact:true}).click();
   check('HTML film visible '+width,await page.locator('.xp-film').isVisible());
   const caption=await page.locator('.xp-film-caption').textContent();await page.locator('.xp-film').getByRole('button',{name:'Next scene',exact:true}).click();
   check('HTML film advances '+width,caption!==await page.locator('.xp-film-caption').textContent());
   await page.getByRole('tab',{name:'Lesson',exact:true}).click();
   await page.locator('[data-html-scene="2"]').click();
   await page.waitForFunction(()=>window.__htmlLesson.video.readyState>=2&&!window.__htmlLesson.video.seeking&&window.__htmlLesson.current()===2);
   check('chapter works before first play '+width,true);
   await page.waitForFunction(()=>document.querySelector('#html-video track').track.cues?.length>0);
   check('embedded native captions '+width,await page.locator('#html-video track').evaluate(t=>t.track.cues.length===5));
   await page.evaluate(()=>{const v=window.__htmlLesson.video;v.muted=true;v.currentTime=0;return v.play()});await page.waitForFunction(()=>window.__htmlLesson.video.currentTime>.15);await page.evaluate(()=>window.__htmlLesson.video.pause());
   check('embedded real video playback '+width,true);
   await page.locator('[data-html-scene="2"]').click();await page.waitForFunction(()=>window.__htmlLesson.current()===2);
   await page.locator('#html-explore-moment').click();
   check('same-page model handoff '+width,await page.evaluate(()=>{const s=window.__htmlLesson.scenes[2];return Object.entries(s.params).every(([k,v])=>window.__explorable.state.params[k]===v)}));
   await page.locator('#html-video-speed').selectOption('1.5');check('speed control '+width,await page.evaluate(()=>window.__htmlLesson.video.playbackRate===1.5));
   check('no horizontal overflow '+width,await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   check('no persistence without consent '+width,await page.evaluate(()=>localStorage.length===0&&sessionStorage.length===0));
   check('no dependent resource requests '+width,resources.length===0,resources);
   check('no script errors '+width,errors.length===0,errors);
   if(!pilot)await page.screenshot({path:join(out,`${receipt.lesson}-${width}.png`)});
   await ctx.close();
  }
  const ctx=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:900}}),p=await ctx.newPage(),nojsResources=[];
  p.on('request',r=>{if(!r.isNavigationRequest()&&!/^(data:|blob:)/.test(r.url()))nojsResources.push(r.url())});await p.goto(pathToFileURL(filename).href);
  check('no-JS full reading',await p.locator('#complete-explanation .lesson-step').count()===5);
  check('no-JS video available',await p.locator('#html-video').count()===1);
  check('no-JS inline figures retain SVG namespace, geometry and description',await p.locator('#complete-explanation .html-static-figure').evaluateAll(figures=>figures.length>=5&&figures.every(f=>{
   const visible=[...f.querySelectorAll('svg')].filter(s=>getComputedStyle(s).display!=='none');
   return visible.length===1&&visible.every(s=>s.namespaceURI==='http://www.w3.org/2000/svg'&&s.getAttribute('aria-label')&&s.viewBox.baseVal.width>0&&s.getBoundingClientRect().height>0&&s.querySelector('text')&&s.querySelector('path,line,rect,circle,polygon'));
  })));
  check('no-JS no dependent resource requests',nojsResources.length===0,nojsResources);
  check('no-JS no horizontal overflow',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));await ctx.close();
  record.ok=true;
 }catch(e){record.ok=false;record.error=e.message}
 records.push(record);await writeFile(join(root,pilot?'evidence/embedded-html-pilot.json':'evidence/embedded-html-results.json'),JSON.stringify(records,null,2)+'\n');console.log(receipt.lesson,record.ok?'PASS':record.error);if(!record.ok)break;
}}finally{await browser.close()}
if(records.some(r=>!r.ok)||records.length!==(pilot?1:20))process.exitCode=1;
