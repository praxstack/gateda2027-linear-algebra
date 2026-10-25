# GATE DA 2027 · Section 2: Linear Algebra

Open [the HTML course](index.html), then **Start lesson 1**. Every primary lesson in `lessons/` is one portable HTML file containing its explanation, live mathematical model, HTML animation, practice, real narrated video, captions, transcript and reference formats. Required resources are embedded; you can copy one lesson into an empty directory and still use it. Internet access is needed only for optional reference links. [The study reference](reference/linear-algebra.html) is HTML too.

The [coverage/practice guide](guide/index.html) links to these consolidated lessons. The original separate exports and [prerequisite map](deliverables/course/index.html) remain available as additional formats. They have been preserved, rather than treated as the primary delivery experience.

The scope follows the [official GATE 2027 DA syllabus](https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf), saved and hashed under `sources/`. Every listed Section 2 topic is mapped to substantive explanations in [coverage.json](guide/coverage.json). This is a complete introductory route across that scope, not an exhaustive exam question bank or a claim of exam readiness.

## What is included

- 20 connected lessons with 100 written explanation steps, interactive mathematical models, alternative explanations and original practice.
- Each lesson has an explorer, SVG/PNG still, Q&A, optional cards, complete static lesson, narrated MP4 with captions, and interactive video with chapters and a return to the live model.
- 20 actual narrated clips, approximately 16 minutes 19 seconds in total. These are concise visual summaries; the written explanations provide the fuller treatment.
- A [study guide](guide/STUDY-GUIDE.md), symbols, common traps, 20 original overview questions and separately available solutions. Questions are authored GATE-style practice, not official previous-year questions.
- A course map with optional progress saving. Saving defaults off; no learner journal has been created.

Use `$teach-pro-max` to recall the installed combined teaching workflow. Teacher 1.2.0 supplies the current engine; Teach Pro Max remains 3.0.2.

## Verification

See [the single-file HTML delivery evidence](evidence/HTML-DELIVERY.html), [the original bundle delivery report](evidence/VERIFIED.md) for tests, screenshots, mathematical review and limitations, and [the teaching installation report](evidence/TEACHING-SETUP.md) for versions, publication and client discovery evidence. Raw receipts remain in `evidence/`; they are outside the source and deliverable content they attest to. Original generated bundles and evidence are retained locally and intentionally excluded from the course source Git commits.

## Open or rebuild

Opening `index.html` directly works for the lesson and static pages. A loopback server supports browser captions and interactive-video cross-frame behavior consistently:

```sh
python3 tools/serve_course.py
```

Open the localhost URL printed by that command. It binds only to `127.0.0.1`; Ctrl-C stops it. The server started for this delivery is recorded in `evidence/live-browser.json`.

The suite was built with the installed Teacher tools and a scoped runtime. To rebuild all outputs on this Mac:

```sh
source /Users/prax/.local/share/prax-teach/runtime/v3/env.sh
python3 tools/build_suite.py --phase all
python3 /Users/prax/.agents/skills/teacher/skills/course/scripts/build_course.py . -o deliverables/course
python3 tools/build_embedded_html.py
```

`build_suite.py` also accepts individual `build`, `test`, `narrate`, and `export` phases and `--only` lesson slugs. Do not use final bundle pages as source inputs; pure source pages are in `deliverables/source-pages/`. Preserve prior timestamped build receipts when rebuilding.
