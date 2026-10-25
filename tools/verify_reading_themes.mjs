// Real course integration checks; no dependency install or learner browser session.
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {loadPlaywright,launch} from '/Users/prax/.agents/skills/teacher/skills/visual-qa/scripts/pw.mjs';

const root=resolve(import.meta.dirname,'..'),out=join(root,'evidence/reading-themes');
await mkdir(out,{recursive:true});
const receipts=JSON.parse(await readFile(join(root,'evidence/embedded-html-build.json'),'utf8'));
const results={checks:[],palettes:[],screenshots:[]};
const ok=(name,value)=>{assert.ok(value,name);results.checks.push(name)};
const pages=['index.html','reference/linear-algebra.html','guide/index.html',...receipts.map(r=>r.file)];
for(const file of pages){
 const source=await readFile(join(root,file),'utf8');
 ok(`${file}: exactly one inline theme component`,(source.match(/id="reading-themes-style"/g)||[]).length===1);
}
for(const r of receipts){
 const original=await readFile(join(root,'deliverables/lessons',r.lesson,'explorer.html'),'utf8'),source=await readFile(join(root,r.file),'utf8');
 const scripts=[...original.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
 ok(`${r.lesson}: every original model/runtime/data script byte retained`,scripts.length>0&&scripts.every(s=>source.includes(s)));
 ok(`${r.lesson}: responsive inline static figures`,source.includes('data-reading-figure="wide"')&&source.includes('data-reading-figure="narrow"')&&!source.includes('<picture>'));
}
const browser=await launch((await loadPlaywright()).chromium);
try{
 for(const width of [1280,390]){
  const context=await browser.newContext({viewport:{width,height:width===390?844:900},reducedMotion:'reduce'}),page=await context.newPage(),errors=[],requests=[];
  await context.addInitScript(()=>{
   window.storageWrites=[];
   for(const method of ['setItem','removeItem','clear']){const fn=Storage.prototype[method];Storage.prototype[method]=function(...args){window.storageWrites.push(method);return fn.apply(this,args)}}
  });
  page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.isNavigationRequest()&&!/^(data:|blob:)/.test(r.url()))requests.push(r.url())});
  await page.goto(pathToFileURL(join(root,receipts[0].file)).href+'?unit=2#interactive-lesson');
  await page.waitForFunction(()=>window.__readingThemes&&window.__explorable);
  const baseline=await page.evaluate(()=>({bg:getComputedStyle(document.body).backgroundColor,font:getComputedStyle(document.body).fontFamily,staticGeometry:[...document.querySelectorAll('#complete-explanation svg')].map(s=>s.innerHTML)}));
  ok(`Original initial appearance ${width}`,await page.evaluate(()=>window.__readingThemes.current===null));
  await page.getByRole('button',{name:'Reading theme: Original',exact:true}).click();
  const dialog=page.getByRole('dialog',{name:'Reading themes',exact:true});
  const palettes=await page.evaluate(()=>window.__readingThemes.palettes);
  assert.equal(palettes.length,10);
  for(const palette of palettes){
   await dialog.getByRole('radio',{name:palette.name,exact:true}).check();
   const observation=await page.evaluate(()=>{
    const rootStyle=getComputedStyle(document.documentElement),body=getComputedStyle(document.body),modal=document.querySelector('dialog'),box=modal.getBoundingClientRect();
    const paint=(s)=>{const el=document.querySelector(s);return getComputedStyle(el).stroke};
    const rgba=css=>{const c=document.createElement('canvas');c.width=c.height=1;const x=c.getContext('2d');x.fillStyle=css;x.fillRect(0,0,1,1);return [...x.getImageData(0,0,1,1).data].slice(0,3)};
    const luminance=css=>rgba(css).map(c=>c/255).map(c=>c<=.04045?c/12.92:((c+.055)/1.055)**2.4).reduce((n,c,i)=>n+c*[.2126,.7152,.0722][i],0);
    const ratio=(a,b)=>{const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
    const panel=getComputedStyle(modal).backgroundColor;
    const muted=getComputedStyle(modal.querySelector('#reading-themes-note')).color;
    const link=getComputedStyle(document.querySelector('.html-delivery-nav a')).color;
    const staticSvg=document.querySelector('#complete-explanation svg[data-reading-figure="'+(innerWidth<=600?'narrow':'wide')+'"]');
    return {current:window.__readingThemes.current,bg:body.backgroundColor,font:body.fontFamily,panel,contrast:{textPage:ratio(body.color,body.backgroundColor),textPanel:ratio(body.color,panel),mutedPage:ratio(muted,body.backgroundColor),mutedPanel:ratio(muted,panel),linkPage:ratio(link,body.backgroundColor),linkPanel:ratio(link,panel)},
     liveBlue:paint('.xp-figure [stroke="var(--blue)"]'),staticBlue:getComputedStyle(staticSvg.querySelector('[stroke="var(--blue)"]')).stroke,staticInk:getComputedStyle(staticSvg.querySelector('[fill="var(--ink)"]')).fill,ink:rootStyle.getPropertyValue('--ink').trim(),semanticBlue:rootStyle.getPropertyValue('--blue').trim(),
     visibleVariant:getComputedStyle(staticSvg).display,namespace:staticSvg.namespaceURI,bounds:{left:box.left,right:box.right,top:box.top,bottom:box.bottom,height:innerHeight,overflow:modal.scrollWidth>modal.clientWidth},cards:[...modal.querySelectorAll('.rt-card')].map(c=>c.getBoundingClientRect().height),overflow:document.documentElement.scrollWidth>innerWidth,
     borderContrast:ratio(getComputedStyle(document.querySelector('#html-video-speed')).borderColor,body.backgroundColor),modelChecks:window.__explorable.check().every(c=>c.ok),staticGeometry:[...document.querySelectorAll('#complete-explanation svg')].map(s=>s.innerHTML),saving:document.querySelector('input[type="checkbox"]').checked,storage:localStorage.length+sessionStorage.length,writes:window.storageWrites,cookies:document.cookie,url:location.href};
   });
   const rgb=hex=>'rgb('+[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)).join(', ')+')';
   assert.equal(observation.current,palette.id);assert.equal(observation.bg,rgb(palette.bg));
   assert.equal(observation.font,baseline.font);assert.deepEqual(observation.staticGeometry,baseline.staticGeometry);
   assert.equal(observation.liveBlue,rgb(palette.group==='Night'?'#adc7e6':'#9ecbff'));assert.equal(observation.staticBlue,observation.liveBlue);
   assert.equal(observation.namespace,'http://www.w3.org/2000/svg');assert.notEqual(observation.staticInk,'rgb(0, 0, 0)');
   assert.ok(Object.values(observation.contrast).every(n=>n>=4.5),JSON.stringify(observation.contrast));
   assert.ok(observation.borderContrast>=3);
   assert.ok(observation.bounds.left>=0&&observation.bounds.right<=width&&!observation.bounds.overflow&&!observation.overflow);assert.ok(observation.cards.every(h=>h>=44));
   assert.ok(observation.bounds.top>=0&&observation.bounds.bottom<=observation.bounds.height);
   assert.ok(observation.modelChecks);assert.equal(observation.saving,false);assert.equal(observation.storage,0);assert.deepEqual(observation.writes,[]);assert.equal(observation.cookies,'');
   const url=new URL(observation.url);assert.equal(url.searchParams.get('theme'),palette.id);assert.equal(url.searchParams.get('unit'),'2');assert.equal(url.hash,'#interactive-lesson');
   delete observation.staticGeometry;
   results.palettes.push({width,palette:palette.id,...observation});
   const shot=`${palette.id}-${width}-dialog.png`;await page.screenshot({path:join(out,shot)});results.screenshots.push(shot);
  }
  ok(`all ten palettes: computed contrast, semantic model and static SVG, geometry, bounds, no persistence ${width}`,true);
  assert.equal(await page.evaluate(()=>{const background=document.querySelector('[role="tab"]');background.focus();return document.activeElement===background}),false);
  await dialog.getByRole('radio',{name:'Graphite',exact:true}).focus();await page.keyboard.press('ArrowRight');assert.equal(await page.evaluate(()=>window.__readingThemes.current),'slate');
  for(let i=0;i<14;i++){await page.keyboard.press('Tab');assert.ok(await page.evaluate(()=>document.activeElement===document.body||!!document.activeElement.closest('dialog')))}
  await page.keyboard.press('Escape');assert.ok(await page.locator('.rt-launch').evaluate(e=>e===document.activeElement));assert.equal(await dialog.isVisible(),false);
  for(const [label,selector] of [['model','.xp-figure'],['static','#complete-explanation .html-static-figure']]){
   const shot=`slate-${width}-${label}.png`;await page.locator(selector).first().screenshot({path:join(out,shot)});results.screenshots.push(shot);
  }
  ok(`keyboard arrows, tab boundary, Escape and focus return ${width}`,true);
  await page.reload();assert.equal(await page.evaluate(()=>window.__readingThemes.current),'slate');assert.equal(await page.getByRole('checkbox',{name:'Remember progress on this device'}).isChecked(),false);
  await page.getByRole('link',{name:'Next lesson',exact:true}).click();await page.waitForFunction(()=>window.__readingThemes?.current==='slate');
  assert.ok(page.url().includes(receipts[1].file.split('/').at(-1)));
  await page.getByRole('link',{name:'Course home',exact:true}).click();await page.waitForFunction(()=>window.__readingThemes?.current==='slate');assert.equal(new URL(page.url()).pathname,pathToFileURL(join(root,'index.html')).pathname);
  await page.getByRole('link',{name:'Study reference and symbols',exact:true}).click();await page.waitForFunction(()=>window.__readingThemes?.current==='slate');
  await page.getByRole('link',{name:'Original practice, solutions and exact syllabus coverage',exact:true}).click();await page.waitForFunction(()=>window.__readingThemes?.current==='slate');
  ok(`URL theme propagates lesson → lesson → home → reference → guide and survives reload ${width}`,true);
  await page.goto(pathToFileURL(join(root,receipts[0].file)).href+'?unit=2&theme=amber#interactive-lesson');
  await page.getByRole('button',{name:'Reading theme: Amber',exact:true}).click();await page.getByRole('button',{name:'Original',exact:true}).click();
  assert.equal(await page.evaluate(()=>window.__readingThemes.current),null);assert.equal(await page.evaluate(()=>getComputedStyle(document.body).backgroundColor),baseline.bg);
  assert.equal(new URL(page.url()).searchParams.has('theme'),false);assert.equal(new URL(page.url()).searchParams.get('unit'),'2');assert.equal(new URL(page.url()).hash,'#interactive-lesson');
  await page.getByRole('button',{name:'Done',exact:true}).click();assert.ok(await page.locator('.rt-launch').evaluate(e=>e===document.activeElement));
  assert.equal(await page.getByRole('checkbox',{name:'Remember progress on this device'}).isChecked(),false);
  ok(`Original resets authored palette and URL, progress stays off ${width}`,true);
  assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);assert.equal((await context.cookies()).length,0);
  ok(`no script errors, cookies or dependent resource requests ${width}`,true);
  await context.close();
 }
 results.ok=true;
}finally{
 await writeFile(join(out,'results.json'),JSON.stringify(results,null,2)+'\n');await browser.close();
}
console.log(JSON.stringify({ok:results.ok,checks:results.checks.length,paletteRuns:results.palettes.length,screenshots:results.screenshots.length},null,2));
