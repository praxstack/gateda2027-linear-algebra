#!/usr/bin/env python3
"""Build reviewed original course sources through the installed Teacher tools."""
import argparse, datetime, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEACHER = Path('/Users/prax/.agents/skills/teacher')
EXP = TEACHER / 'skills/explorable/scripts'
NODE = 'node'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--phase', choices=['build','test','narrate','export','all'], default='build')
    a = ap.parse_args()
    logs = ROOT/'evidence/build-logs'; logs.mkdir(parents=True, exist_ok=True)
    shared = ROOT/'src/course.model.js'
    results = []
    for source in sorted((ROOT/'src/lessons').glob('*.lesson.js')):
        slug = source.name.removesuffix('.lesson.js')
        if a.only and slug not in a.only:
            continue
        out = ROOT/'deliverables/lessons'/slug; out.mkdir(parents=True, exist_ok=True)
        source_dir = ROOT/'deliverables/source-pages'/slug
        source_dir.mkdir(parents=True, exist_ok=True)
        page = source_dir/'explorer.html'; video = out/'lesson.mp4'
        cmds = {
            'build': [sys.executable, str(EXP/'build.py'), str(source), '--include', str(shared), '-o', str(page)],
            'test': [NODE, str(EXP/'test_lesson.mjs'), str(page)],
            'narrate': [sys.executable, str(EXP/'narrate.py'), str(page), '-o', str(video), '--engine', 'kokoro', '--voice', 'af_heart', '--fps', '24', '--crf', '24'],
            'export': [NODE, str(EXP/'bundle_lesson.mjs'), str(page), '--out', str(out), '--video', str(video), '--timing', str(video.with_suffix('.timing.json'))],
        }
        phases = ['build','test','narrate','export'] if a.phase == 'all' else [a.phase]
        for phase in phases:
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
            record = {'lesson': slug, 'phase': phase, 'argv': cmds[phase], 'cwd': str(ROOT), 'sourceSha256': sha(source), 'sharedSha256': sha(shared), 'engineResolved': str(TEACHER.resolve()), 'at': stamp}
            start = time.monotonic()
            try:
                r = subprocess.run(cmds[phase], cwd=ROOT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), capture_output=True, text=True, timeout=1200 if phase=='narrate' else 180)
                record.update(returncode=r.returncode, stdout=r.stdout, stderr=r.stderr)
            except subprocess.TimeoutExpired as exc:
                record.update(returncode=124, timeout=True, stdout=str(exc.stdout or ''), stderr=str(exc.stderr or ''))
            if record['returncode'] == 0 and phase == 'export':
                # The course map's normal build discovers these authored videos.
                videos = ROOT/'videos'; videos.mkdir(exist_ok=True)
                record['courseVideoCopies'] = []
                for suffix in ['.mp4', '.vtt', '.timing.json']:
                    source_media = out/('lesson'+suffix)
                    destination = videos/(slug+suffix)
                    shutil.copy2(source_media, destination)
                    record['courseVideoCopies'].append({'path': str(destination), 'sha256': sha(destination)})
            record['seconds'] = time.monotonic()-start
            (logs/f'{slug}-{phase}-{stamp}.json').write_text(json.dumps(record, indent=2)+'\n')
            results.append({k:record[k] for k in ['lesson','phase','returncode','seconds','sourceSha256','sharedSha256']})
            (ROOT/'evidence/build-latest.json').write_text(json.dumps(results, indent=2)+'\n')
            print(slug, phase, record['returncode'], round(record['seconds'],2), flush=True)
            if record['returncode']:
                print((record.get('stdout','')+record.get('stderr',''))[-1800:], flush=True)
                return record['returncode']
    return 0

if __name__=='__main__':
    raise SystemExit(main())
