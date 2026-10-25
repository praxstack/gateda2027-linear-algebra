# Editable original lesson source

`course.model.js` contains pure finite-dimensional real linear-algebra models, shared drawing primitives and the LESSON metadata adapter. `lessons/*.lesson.js` contains 20 original lessons with five substantial written steps each, five concise narrated summary scenes, alternate explanations, checked worked examples, counterexamples and optional original GATE-style practice. Topic-specific models drive both numbers and graphics. There are no remote code dependencies, network calls or learner-state writes in these authored sources.

Reviewed authored code may be built through the existing Teacher builder:

```sh
source '/Users/prax/.local/share/prax-teach/runtime/v3/env.sh'
python3 '/Users/prax/.agents/skills/teacher/skills/explorable/scripts/build.py' \
  'src/lessons/01-vectors.lesson.js' \
  --include 'src/course.model.js' -o 'deliverables/lessons/01-vectors/explorer.html'
```

Run that command from the course project root. The root task owns build orchestration, narrated media, six-format export and delivered-file validation. Existing `tools/build_suite.py` is the root’s full-suite entry when available; do not replace it with a second export implementation.

`../course.json` gives the connected source manifest and final relative format paths. `math-checks.json` records 64 actual passing authored invariant checks and 219 finite-state samples; these support model arithmetic, not independent factual, visual or media certification. The root delivery evidence separately records browser interactions, rendered figures, offline/static behavior, narration and exports.

`author-film-summaries.py` is the deterministic local authoring utility that writes the five original narrated summaries into each lesson. It does not generate audio or video. The film is deliberately a concise visual summary; the complete explanation is in the written lesson and static exports.
