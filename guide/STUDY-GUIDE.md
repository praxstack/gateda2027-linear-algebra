# GATE DA 2027 · Linear Algebra

This course follows the official GATE 2027 DA Section 2 scope saved under `sources/`. Explanations, models and all GATE-style questions are original. They are not actual previous-year questions. MIT OCW 18.06 is the independent mathematical reference. The course uses finite-dimensional real vector spaces unless a complex eigenvalue is explicitly discussed.

Start with a complete explanation and its figure. Move a control to inspect the mechanism. Optional practice, answer reveals and navigation do not require a prior attempt. A watched video or completed page does not establish understanding; use a fresh case and explain the reasoning to check your own transfer.

## Connected route

| Lesson | What the mechanism explains | Use next |
|---|---|---|
| 01 · Vectors and combinations | Scaling directions and adding head to tail; span as reachability | Write a matrix product as a column combination |
| 02 · Vector spaces | Set, field and operations; why zero and closure matter | Distinguish a space from a translated shape |
| 03 · Subspaces | Inherited operations and a universal combination test | Prove homogeneous solution sets are subspaces |
| 04 · Dependence | Nontrivial zero relations expose redundancy | Remove a vector without changing the span |
| 05 · Basis and dimension | Independent spanning directions give unique coordinates | Reconstruct a vector in another basis |
| 06 · Matrices and maps | Columns are basis images; linearity preserves combinations | Check input/output dimensions and kernels |
| 07 · Special and block matrices | Structure, orthogonal matrices and compatible ordered block products | Avoid commuting blocks or confusing rectangular shapes |
| 08 · Systems | Column reachability and row constraints; ranks decide consistency | Separate no, one and infinitely many solutions |
| 09 · Gaussian elimination | Reversible operations reveal pivots and contradictions | Verify a solution in the original equations |
| 10 · Rank and nullity | Reachable directions plus invisible freedoms account for all inputs | Count freedoms using the number of columns |
| 11 · Determinants | Signed area/volume scaling; collapse and orientation | Track row-operation effects for square matrices |
| 12 · Eigenvalues | Singular shifts of A−λI find special scales | Check roots with trace and determinant |
| 13 · Eigenvectors and diagonalization | An eigenvector basis decouples the map | Distinguish repeated roots from enough eigenvectors |
| 14 · Orthogonality | Perpendicular unit directions preserve inner products | Use transpose for orthonormal coordinates |
| 15 · Projections and least squares | Perpendicular residual minimizes Euclidean error | State full-column-rank assumptions for inverse formulas |
| 16 · Projection/idempotent matrices | P²=P fixes the range; symmetry makes the projection orthogonal | Distinguish oblique from nearest-point projection |
| 17 · Quadratic forms | Directional signs and the symmetric part classify definiteness | Separate strict, weak and mixed signs |
| 18 · LU | Elimination multipliers become reusable factors | Apply row permutations to the matrix and right side |
| 19 · SVD | Orthogonal direction changes around nonnegative stretches | Connect rank, kernel, approximation and pseudoinverse |
| 20 · Synthesis | Choose a test from its hypotheses and the actual question | Transfer to a fresh mixed problem |

The root `course.json` is the editable prerequisite map and format-link manifest. The HTML study guide links each lesson’s explorer, still, Q&A, optional cards, complete static lesson, narrated video and interactive video. A link is a location, not a claim that a particular export has passed runtime validation: consult the delivery evidence.

## Symbols and dimensions

- ℝ: real numbers. ℝⁿ: real columns with n coordinates. A scalar is one real number.
- `u,v,x,b`: vectors; zero is the additive identity. A nonzero eigenvector is different from the zero-inclusive eigenspace.
- `A ∈ ℝ^(m×n)`: m output rows and n input columns; `Ax ∈ ℝ^m` for `x ∈ ℝ^n`.
- `Aᵀ`: transpose; `Iₙ`: n×n identity; `A⁻¹`: two-sided inverse, when it exists for a square matrix.
- `span`: all linear combinations. A basis is independent and spanning. Dimension counts basis vectors.
- `ker A`: all inputs mapped to zero. `rank A`: image dimension. `nullity A`: kernel dimension; rank plus nullity equals n.
- `[A|b]`: augmented matrix. Equal coefficient and augmented ranks give consistency. Add rank n for uniqueness.
- `det A`: signed volume multiplier of a square matrix. `tr A`: sum of diagonal entries.
- `λ`: eigenvalue; `Av=λv`, with `v≠0`. `S⁻¹AS=Λ`: similarity using an eigenvector basis.
- `uᵀv`: dot product. `‖u‖=√(uᵀu)`: Euclidean norm. Orthonormal means pairwise perpendicular and unit length.
- `P`: projection when `P²=P`; an orthogonal projection also satisfies `Pᵀ=P`.
- `q(x)=xᵀAx`: quadratic form; use `(A+Aᵀ)/2` for its real symmetric representation.
- `PA=LU`: pivoted factorization; P permutes rows, L is lower triangular, U upper triangular.
- `A=UΣVᵀ`: SVD. `σᵢ≥0` are singular values. `A⁺`: pseudoinverse.

## Reading a model correctly

All quantities come from the authored executable model. Display values are rounded to three decimals; mathematical checks use unrounded values with tolerance 10⁻⁹. A narrow-screen figure is drawn in a separate 340-unit stacked layout, and a desktop figure uses a 700-unit layout. These are viewing coordinates, not measured data.

Two-dimensional pictures illustrate mechanisms; the written theorem states its general dimensions and assumptions. The controls have finite ranges and sometimes select a few exact cases. They never redefine the mathematical domain. A successful sample cannot prove universal closure, independence for arbitrary inputs, or definiteness in every direction. Use the symbolic proof in the written steps.

The quadratic-form circle encodes the sign of the form on unit directions. It is not a surface-height plot or a contour. The SVD curve is the actual transformed unit circle; its semiaxis lengths are singular values. A matrix figure displays the actual model entries, not a diagram of an unspecified algorithm.

## Common traps to revisit

1. A set containing zero may still fail closure. A translated solution family is usually affine, not a subspace.
2. Dependence means redundancy in the supplied collection; a dependent collection can still span the full space.
3. Rank-nullity uses columns. Transpose preserves rank but generally changes nullity.
4. A zero determinant does not decide consistency for a nonhomogeneous system.
5. Row reduction preserves solution sets; similarity preserves the represented map and eigenvalues.
6. Repeated eigenvalues may be diagonalizable or defective. The field matters for real rotations.
7. Rectangular orthonormal columns do not supply a two-sided inverse.
8. Idempotent alone permits oblique projection. Least-squares inverse formulas need full column rank.
9. Positive determinant alone does not imply positive definiteness. Singular values discard eigenvalue signs.
10. LU without pivoting can fail for an invertible matrix. Singular matrices can still have LU forms.
11. SVD always exists for real rectangular matrices. A truncated approximation is exact only when omitted singular values are zero.

## Optional practice and separate solutions

The HTML study guide includes one original question from each lesson, followed by a separate solution section. Try a fresh case only when you want to; answers and explanations remain available immediately. For a deeper check, justify the relevant hypothesis, calculate, and substitute into the original expression. No learner journal or saved progress is created by this guide.
