# GATE DA 2027 — Section 2: Linear Algebra

Goal: understand the mechanisms behind every official Section2 topic, work original GATE-style examples, and transfer the reasoning to unfamiliar matrices. Viewing or completing artifacts is not evidence of mastery.

Scope source: sources/DA_GATE2027_Syllabus.pdf, official IITMadras2027. Source explanations, diagrams, models and questions authored here are original; questions are marked GATE-style, never represented as actual previous-year questions. Independent reference MIT OCW18.06.

Delivery: connected20-lesson course, complete explanation-first reading/interactive models, editable semantic JS, mobile figures, full no-JS static fallback, optional Q&A/cards/practice, narrated MP4/VTT/timing and interactive video wherever the verified pipeline supports. No learner journal, localStorage opt-in or remote state enabled by default. A course manifest/coverage map must point every official syllabus item to concrete complete lessons, not headings or placeholders.

Pedagogy: intuition → mechanism → formal meaning → worked example → counterexample/limit → optional fresh-case practice. No attempt barrier before explanation. Define symbols and dimensions on first use, distinguish geometric 2D illustration from arbitrary-dimensional theorem. State real-field and finite-dimensional assumptions. Separate exact algebra from rounded display/tolerance.

Critical mathematical boundaries:
- A vector space is over a specified field; zero/closure are necessary and must be paired with inherited axioms for subspaces. A line not through origin is not a subspace. An empty set is not a subspace.
- Independence means only the trivial zero combination; dimensions refer to span/basis and may differ from number of supplied vectors. Include nontrivial zero relations for dependent examples.
- Ax=b consistency is rank(A)=rank([A|b]); unique iff rank(A)=n with consistency; rank-nullity uses number of columns n. Rectangular shapes must be explicit.
- Determinants are for square matrices, oriented area/volume scaling; row swaps change sign and singularity means zero determinant.
- Eigenvectors are nonzero, eigenspaces include zero. Repeated eigenvalues need not imply diagonalizability; real matrices can have complex eigenvalues. Similarity is not an arbitrary row reduction.
- Orthogonal matrices obey Q^TQ=I, have inverse transpose and determinant±1; orthonormal columns can be rectangular, distinguish from square orthogonal matrices.
- A projection is idempotent P²=P; an orthogonal projection also symmetric. Idempotent alone can be oblique. Least-squares normal formula requires full column rank; pseudoinverse handles general case.
- Partitioned multiplication requires matching block dimensions and preserves product order. Matrix products generally do not commute.
- For real quadratic forms use the symmetric part; definiteness is determined by signs of eigenvalues for real symmetric matrices. Distinguish semidefinite from definite and zero from a saddle example.
- LU without pivoting can fail even for invertible A; show PA=LU with a swap when needed. Singular matrices can still admit some LU forms; do not overstate equivalence.
- SVD exists for every real m×n matrix, singular values are nonnegative square roots of A^TA eigenvalues, rank counts positive singular values, sign ambiguity of paired vectors is harmless. Distinguish full vs reduced shapes, and low-rank approximation from exact decomposition.

Verification: each authored model has numerical/algebraic invariant checks and independent known examples; run actual lesson interactions, offline/no-JS fallbacks, mobile/desktop visual QA, figures/text relationship inspection, video decoder/caption/chapter behavior. Record missing runtime and subjective/human observations separately. No paid service/API or uploaded learner data. Keep all project output in this directory.
