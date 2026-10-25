#!/usr/bin/env python3
"""Consolidate reviewed lesson bundles into portable single-file HTML lessons."""
import base64
import hashlib
import html
import json
import mimetypes
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def data_uri(p):
    mime = {'svg': 'image/svg+xml', 'vtt': 'text/vtt', 'tsv': 'text/tab-separated-values'}.get(p.suffix[1:]) or mimetypes.guess_type(str(p))[0] or 'application/octet-stream'
    return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode('ascii')

def main_fragment(path):
    source = path.read_text()
    match = re.search(r'<main[^>]*>(.*?)</main>', source, re.S)
    if not match:
        raise ValueError(f'No main in {path}')
    text = match.group(1)
    def inline(match):
        attribute, value = match.groups()
        if value.startswith(('data:', '#', 'https:', 'http:', 'mailto:')):
            return match.group(0)
        if value == 'explorer.html':
            return f'{attribute}="#interactive-lesson"'
        target = path.parent / value
        if not target.is_file():
            raise ValueError(f'Missing asset {target}')
        return f'{attribute}="{data_uri(target)}"'
    return re.sub(r'(src|srcset|href)="([^"]+)"', inline, text)

STYLE = '''
.html-delivery-nav{padding:16px max(20px,calc((100vw - 1240px)/2));display:flex;gap:14px 22px;flex-wrap:wrap;border-bottom:1px solid var(--rule,#aaa);font:16px/1.6 system-ui,sans-serif}
.html-delivery-nav a,.embedded-lesson a{color:var(--blue,#245a99);text-underline-offset:3px}
.embedded-lesson{max-width:1080px;margin:40px auto;padding:28px 30px;border-top:1px solid var(--rule,#aaa);font:19px/1.75 Vollkorn,Georgia,serif;overflow-wrap:anywhere}
.embedded-lesson h2{font-size:30px;line-height:1.25;margin:32px 0 18px}.embedded-lesson h3{font-size:23px;line-height:1.4}
.embedded-lesson video{display:block;width:100%;max-height:650px;background:#111;margin:20px 0}
.embedded-lesson .html-chapters{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0}
.embedded-lesson button,.embedded-lesson select{font:inherit;font-size:16px;padding:10px 14px;border:1px solid currentColor;border-radius:5px;color:inherit;background:transparent;max-width:100%}
.embedded-lesson button{cursor:pointer}.embedded-lesson button:focus-visible,.embedded-lesson a:focus-visible{outline:3px solid #c8781a;outline-offset:4px}
.embedded-lesson details{margin:20px 0;padding:16px 0;border-top:1px solid var(--rule,#aaa)}.embedded-lesson summary{cursor:pointer;font-weight:600}
.embedded-lesson img,.embedded-lesson svg{max-width:100%;height:auto}.embedded-lesson figure{margin:24px 0}.embedded-lesson figcaption,.embedded-lesson .note{font-size:17px;opacity:.88}
.embedded-lesson .readouts{display:flex;flex-wrap:wrap;gap:12px 24px;font:16px/1.6 monospace}.embedded-lesson .readouts span b{display:block}
.embedded-lesson .lesson-step{padding:20px 0 35px;border-bottom:1px solid var(--rule,#aaa)}.embedded-lesson .sources{font-size:16px}
.embedded-lesson table{max-width:100%;display:block;overflow:auto}.embedded-lesson pre{white-space:pre-wrap;overflow-wrap:anywhere}
.embedded-lesson .html-status{font-size:16px;min-height:1.6em}.embedded-lesson .html-transcript li{margin-bottom:18px}
@media(max-width:600px){.embedded-lesson{padding:20px;margin:20px auto;font-size:18px}.embedded-lesson h2{font-size:27px}.html-delivery-nav{font-size:15px;gap:10px 16px}.embedded-lesson .html-chapters{display:grid}.embedded-lesson .html-chapters button{text-align:left}}
@media print{.html-delivery-nav,.embedded-lesson video,.embedded-lesson .html-chapters,.embedded-lesson .html-playback{display:none}.embedded-lesson details>div{display:block}.embedded-lesson{max-width:none;padding:0;font-size:12pt}}
'''

PLAYER = '''
(()=>{
const video=document.querySelector('#html-video'), status=document.querySelector('#html-video-status');
const scenes=JSON.parse(document.querySelector('#html-video-scenes').textContent);
// Browsers truncate seek positions to microseconds; retain the intended chapter
// when a binary floating-point boundary lands just below its authored start.
const current=()=>{let n=0;for(let i=0;i<scenes.length;i++)if(video.currentTime+0.000002>=scenes[i].start)n=i;return n};
// These course clips are 24 fps. Seek one frame inside the chapter so a paused
// decoder displays its new scene rather than the preceding frame at the seam.
document.querySelectorAll('[data-html-scene]').forEach(button=>button.addEventListener('click',()=>{
const scene=scenes[Number(button.dataset.htmlScene)],seek=()=>{video.currentTime=Math.min(video.duration||Infinity,scene.start+1/24)};
if(video.readyState===0){video.addEventListener('loadedmetadata',seek,{once:true});video.load()}else seek();
status.textContent='Chapter: '+scene.chapter;
}));
document.querySelector('#html-video-speed').addEventListener('change',e=>{video.playbackRate=Number(e.target.value)});
document.querySelector('#html-explore-moment').addEventListener('click',()=>{
video.pause();const scene=scenes[current()];window.__explorable.show('lesson');window.__explorable.goStep(scene.step,{focus:false});window.__explorable.setParams(scene.params);document.querySelector('.xp-figure').scrollIntoView({block:'center',behavior:'instant'});status.textContent='Exploring: '+scene.chapter;
});
window.__htmlLesson={video,scenes,current};
})();
'''

PAGE_STYLE = '''
:root{color-scheme:light dark;--paper:#fcfbf7;--ink:#242827;--line:#d7d5cb;--accent:#215d87}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:19px/1.7 Charter,Georgia,serif}main{max-width:1080px;margin:auto;padding:50px 28px 70px}h1{font-size:clamp(36px,6vw,62px);line-height:1.1;max-width:22ch;margin:15px 0 25px}h2{line-height:1.3;margin-top:45px}a{color:var(--accent);text-underline-offset:4px}a:focus-visible{outline:3px solid #b06a13;outline-offset:5px}.eyebrow{font:14px/1.6 system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase}.start{display:inline-block;padding:12px 18px;border:1px solid var(--accent);border-radius:4px;margin:15px 0}.lessons{list-style:none;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 30px}.lessons li{padding:22px 0;border-top:1px solid var(--line)}.lessons li p{margin:7px 0 0;font-size:17px}.number{display:block;font:13px/1.6 system-ui,sans-serif;opacity:.7}.lessons a{font-size:23px;line-height:1.3}.note{font-size:17px;max-width:75ch}code{font-size:.87em;overflow-wrap:anywhere}.table-wrap{overflow-x:auto}table{border-collapse:collapse;font-size:17px}th,td{padding:12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}p,li{overflow-wrap:anywhere}footer{margin-top:45px;border-top:1px solid var(--line);padding-top:20px}@media(max-width:650px){main{padding:32px 20px}.lessons{grid-template-columns:1fr}body{font-size:18px}}@media(prefers-color-scheme:dark){:root{--paper:#1e2c25;--ink:#f0eee5;--line:#627168;--accent:#b9d7ed}}@media print{body{background:white;color:black}main{max-width:none;padding:0}.lessons{display:block}.start{display:none}}
'''

def markdown_reference(text):
    # Only this project's reviewed Markdown is accepted; no executable HTML input.
    def inline(value):
        value = html.escape(value)
        value = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',value)
        value = re.sub(r'`([^`]+)`',r'<code>\1</code>',value)
        return value
    result, paragraph, listing, table = [], [], False, False
    def flush():
        if paragraph:
            result.append('<p>'+inline(' '.join(paragraph))+'</p>');paragraph.clear()
    for line in text.splitlines()+['']:
        if not line.strip():
            flush()
            if listing:result.append('</ul>');listing=False
            if table:result.append('</tbody></table></div>');table=False
        elif line.startswith('#'):
            flush();n=len(line)-len(line.lstrip('#'));result.append(f'<h{n}>'+inline(line[n:].strip())+f'</h{n}>')
        elif line.startswith('|'):
            flush()
            cells=[x.strip() for x in line.strip('|').split('|')]
            if all(re.fullmatch(r'[-: ]+',x) for x in cells):continue
            if not table:result.append('<div class="table-wrap"><table><tbody>');table=True
            result.append('<tr>'+''.join('<td>'+inline(c)+'</td>' for c in cells)+'</tr>')
        elif line.startswith('- ') or re.match(r'\d+\. ',line):
            flush()
            if not listing:result.append('<ul>');listing=True
            result.append('<li>'+inline(re.sub(r'^(?:- |\d+\. )','',line))+'</li>')
        else:paragraph.append(line)
    return '\n'.join(result)

def course_pages(receipts):
    cards=[]
    for n,r in enumerate(receipts,1):
        data=json.loads((ROOT/'deliverables/lessons'/r['lesson']/'lesson-data.json').read_text())
        cards.append(f'<li><span class="number">LESSON {n:02d}</span><a href="{r["file"]}">{html.escape(data["title"])}</a><p>{html.escape(data["subtitle"])}</p></li>')
    page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Linear Algebra · GATE DA 2027</title><style>{PAGE_STYLE}</style></head><body><main><p class="eyebrow">GATE DA 2027 · Section 2</p><h1>Linear Algebra</h1><p>Twenty connected HTML lessons, from vectors to singular value decomposition. Each lesson contains its interactive visualization, HTML animation, complete explanation, optional practice, narrated video, captions and transcript.</p><a class="start" href="{receipts[0]['file']}">Start lesson 1: Vectors and linear combinations</a><p class="note">Open a lesson and keep everything together. Required media and code are embedded in that one HTML file; you can copy it elsewhere and use it offline. Progress saving is off unless you enable it.</p><p><a href="reference/linear-algebra.html">Study reference and symbols</a> · <a href="guide/index.html">Syllabus mapping and original practice</a> · <a href="deliverables/course/index.html">Optional prerequisite map</a></p><h2>The course</h2><ol class="lessons">{''.join(cards)}</ol><footer><p>Scope: <a href="https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf">official GATE 2027 DA syllabus</a>. Independent mathematical reference: <a href="https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/">MIT OCW 18.06</a>. All lesson wording, models and GATE-style practice are original. Completing a page does not establish mastery.</p><p>Ask your tutor to go deeper, show another example, change the visualization or explain a specific step. Teaching continues in your HTML lessons.</p></footer></main></body></html>'''
    (ROOT/'index.html').write_text(page)
    reference=ROOT/'reference';reference.mkdir(exist_ok=True)
    body=markdown_reference((ROOT/'guide/STUDY-GUIDE.md').read_text())
    (reference/'linear-algebra.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Linear Algebra study reference</title><style>{PAGE_STYLE}</style></head><body><main><a href="../index.html">Back to the course</a>{body}<p><a href="../guide/index.html">Original practice, solutions and exact syllabus coverage</a></p></main></body></html>')

def main():
    target = ROOT/'lessons'; target.mkdir(exist_ok=True)
    bundles = sorted(p for p in (ROOT/'deliverables/lessons').iterdir() if p.is_dir())
    names = [f'{i:04d}-{p.name.split("-",1)[1]}.html' for i,p in enumerate(bundles,1)]
    receipts = []
    for i, folder in enumerate(bundles):
        data = json.loads((folder/'lesson-data.json').read_text())
        source = (folder/'explorer.html').read_text()
        source = source.replace('href="static.html"', 'href="#complete-explanation"')
        # The original bundle's no-script page uses its sibling figure files.
        # This portable edition instead uses the fully inlined reading below.
        source = re.sub(r'<noscript>.*?</noscript>', '<noscript><style>.html-playback,.html-chapters{display:none}</style><section class="embedded-lesson"><p>JavaScript is off. <a href="#complete-explanation">Read the complete illustrated lesson</a> below. The embedded video and its native controls remain available.</p></section></noscript>', source, flags=re.S)
        scene_data = data['video']['scenes']
        safe_scenes = json.dumps(scene_data,ensure_ascii=False).replace('<',chr(92)+'u003c')
        chapters = ''.join(f'<button type="button" data-html-scene="{n}">{n+1}. {html.escape(s["chapter"])}</button>' for n,s in enumerate(scene_data))
        transcript = ''.join(f'<li><strong>{html.escape(s["chapter"])}</strong><p>{html.escape(s["say"])}</p></li>' for s in scene_data)
        navigation = '<nav class="html-delivery-nav" aria-label="Course and lesson sections"><a href="../index.html">Course home</a><a href="#interactive-lesson">Explore &amp; HTML film</a><a href="#narrated-lesson">Watch &amp; listen</a><a href="#complete-explanation">Read everything</a><a href="#lesson-reference">Q&amp;A &amp; cards</a>'
        if i: navigation += f'<a href="{names[i-1]}">Previous lesson</a>'
        if i+1 < len(names): navigation += f'<a href="{names[i+1]}">Next lesson</a>'
        navigation += '</nav>'
        extra = f'''<section class="embedded-lesson" id="narrated-lesson" aria-labelledby="html-watch-heading">
<h2 id="html-watch-heading">Watch and listen</h2><p>This narrated visual summary is embedded in this HTML file. The complete explanation and interactive model are on this same page. Nothing needs downloading separately.</p>
<video id="html-video" controls playsinline preload="none" poster="{data_uri(folder/'still.png')}" aria-label="Narrated lesson: {html.escape(data['title'],quote=True)}" src="{data_uri(folder/'lesson.mp4')}"><track kind="captions" label="English" srclang="en" default src="{data_uri(folder/'lesson.vtt')}"></video>
<div class="html-playback"><label for="html-video-speed">Playback speed </label><select id="html-video-speed"><option value="0.75">0.75×</option><option value="1" selected>1×</option><option value="1.25">1.25×</option><option value="1.5">1.5×</option></select> <button id="html-explore-moment" type="button">Explore this moment in the live model</button></div>
<div class="html-chapters" aria-label="Video chapters">{chapters}</div><p class="html-status" id="html-video-status" role="status">Choose a chapter or use the video controls.</p>
<details><summary>Read the narration transcript</summary><ol class="html-transcript">{transcript}</ol></details></section>
<section class="embedded-lesson" id="complete-explanation" aria-labelledby="html-reading-heading"><h2 id="html-reading-heading">Complete explanation</h2>{main_fragment(folder/'static.html')}</section>
<section class="embedded-lesson" id="lesson-reference" aria-labelledby="html-reference-heading"><h2 id="html-reference-heading">Questions, alternative explanations and optional cards</h2><details><summary>Open questions and explanations</summary><div>{main_fragment(folder/'qa.html')}</div></details><details><summary>Open optional revision cards</summary><div>{main_fragment(folder/'cards.html')}</div></details><p>Ask your tutor for a deeper proof, another example or a different visualization. Practice and saving remain optional.</p></section>
<script id="html-video-scenes" type="application/json">{safe_scenes}</script><script>{PLAYER}</script>'''
        source = source.replace('</head>', '<style>'+STYLE+'</style></head>', 1)
        source = source.replace('<body>', '<body>'+navigation+'<div id="interactive-lesson"></div>', 1)
        source = source.replace('</body>', extra+'</body>', 1)
        path = target/names[i];path.write_text(source)
        receipts.append({'lesson': folder.name, 'file':str(path.relative_to(ROOT)), 'sha256':digest(path),'bytes':path.stat().st_size,'originalExplorerSha256':digest(folder/'explorer.html'),'embeddedVideoSha256':digest(folder/'lesson.mp4'),'embeddedCaptionsSha256':digest(folder/'lesson.vtt')})
    (ROOT/'evidence/embedded-html-build.json').write_text(json.dumps(receipts,indent=2)+'\n')
    course_pages(receipts)
    print(f'Built {len(receipts)} single-file lessons, {sum(x["bytes"] for x in receipts)/1024/1024:.1f} MiB total')

if __name__=='__main__':main()
