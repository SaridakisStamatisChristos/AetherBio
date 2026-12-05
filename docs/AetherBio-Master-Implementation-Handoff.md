# AetherBio — Master Implementation Handoff

**Wave III / 08 · Specification revision 1.0 · 2026-12-04**  
**Target:** https://github.com/SaridakisStamatisChristos/AetherBio  
**Predecessor:** AetherMaterials. **Successor:** AetherEconomics.  
**Authority:** design, read-only repository inspection and executable mathematical reference calculations only. No repository mutation. A–F = initial functional release; G–L = subsequent advanced expansion. Exactly 60 individually gated packages. Implementation evidence starts OPEN.

## 1. Product vision and delivery boundary

AetherBio is a scientific workstation for understanding biological systems through mathematical models, not a simulator of arbitrary living organisms. Its principal artifacts are explicitly formulated population models, biochemical reaction networks, abstract gene-regulatory models, compartmental epidemiological teaching models, simulation trajectories, and independently inspectable scientific results. Its purpose is to let students, educators, computational biologists and interdisciplinary researchers construct a mathematical hypothesis, inspect its assumptions, compare deterministic and stochastic implications, run a repeatable experiment and publish an intelligible representation of the outcome. A model is an abstraction, a simulation is conditional on that abstraction, and a fitted parameter is not automatically an observed biological fact. These distinctions must be visible everywhere: the editor, numerical engine, plotting, tables, exported data and scientific report.

A two-day initial sprint is an ambitious engineering target, not a duration guarantee. A–F deliberately reuse scientific libraries and implement a restricted but complete model language with real user-facing workflows. The initial population laboratory provides exponential and logistic growth, Lotka–Volterra, simple competition and structured compartments. The biochemical laboratory provides mass-action ordinary differential equations (ODEs), enzyme saturation, reversible reactions, and finite integer-count stochastic simulation of generic reaction networks. The regulatory laboratory provides abstract positive/negative interactions, Hill functions, a minimal negative-feedback circuit and synchronous Boolean networks. The epidemiology laboratory provides aggregate, hypothetical SIR and SEIR demonstrations with clearly declared assumptions, no real pathogen-specific calibration, no individual-level targeting and no use as operational health forecasts. Analysis includes conservation, steady-state residuals, numerical stability, parameter sweeps, repeated seeded simulations, and uncertainty visualization. G–L add interoperable model standards, stiff-system diagnostics, structural analysis, model fitting on benign synthetic systems, constraint-based metabolism, advanced experiments and scalable execution.

All processing is local-first and CPU-capable, with native Windows and Ubuntu support. A GPU is neither a prerequisite nor an excuse for loss of scientific fidelity. No cloud service, paid API, account, LLM or Blender. Runtime assets must be bundled and the scientific engine usable headlessly. Initial installation may fetch dependencies; a prepared wheelhouse provides offline installation. The software is not an authoritative clinical, public-health, genetic-engineering, wet-lab, biosafety, environmental-release or agricultural decision system. All examples use abstract or benign model systems. Exclude sequence design, pathogen engineering, optimization of harmful biological traits, lab protocols, real-agent transmission optimization and operational disease intervention recommendations. General mathematical tools are not clinical recommendations. Do not silently extend the domain during implementation.

### 1.1 Complete user journeys

1. **Population dynamics:** open logistic growth, edit initial size, growth rate and carrying capacity with explicit time units; compare closed form and numerical solution, display equilibrium and a phase line, sweep an allowed parameter and export all values. Predator–prey examples are hypothetical aggregate populations, with a choice between unbounded Lotka–Volterra assumptions and a separate logistic prey model. Inspect trajectories and stability classifications, not claims about particular ecosystems.
2. **Reaction network:** create a fixed-volume compartment, species and directed reactions by selecting stoichiometric coefficients and typed rate laws. View the stoichiometry matrix, rates, units, conserved quantities and result curves. Compare reversible first-order equilibrium to analytic reference and run generic count-based stochastic realizations. A drawn connection has no kinetic semantics until it is declared in the typed model. Continuous concentration states cannot be converted to integer counts by hidden rounding.
3. **Regulatory network:** edit a dimensionless Hill feedback model or Boolean truth table, run and examine concentration or logical trajectories, view directed signed influence edges with distinct reaction and regulation types, compare initial states. A Boolean attractor is for the declared update rule, not evidence of a stable real cell. No sequence-level design, organism-specific interventions, biological engineering objectives or optimization of hazardous biological functions.
4. **Compartmental teaching:** compare hypothetical SIR versus SEIR curves under declared homogeneous mixing, constant parameters and closed population assumptions. Show population accounting, flow between compartments, and theoretical dimensionless threshold with the regime labeled. Keep the example nondisease-specific; no input of real outbreak identifiers, inferred pathogen parameters, or recommendation to change human behavior. Numerical results are illustrative model outputs, not real forecasts. Display fractions and counts separately.
5. **Experiment workbench:** clone a model, define a sweep or replicate plan, record solver configuration, seeds and observation times, run locally and compare immutable result bundles. Inspect failed simulations without mixing their partial arrays into valid summary statistics. Record a table of assumptions and limitations with each experiment.
6. **Research presentation:** choose network/phase/time-series views, create a scientific plate, save the layout, animate only recorded states and explicitly labeled interpolated presentation frames, export SVG, PNG, scientific CSV/NPZ/JSON and MP4 if FFmpeg is installed. Preserve the same legend, units, method and provenance in exports. AetherScholar can consume the experiment evidence package, while AetherGrid can ingest typed tabular results without rerunning the model.

### 1.2 Requirement ledger and claims

| ID | Hard requirement | Owners | Acceptance evidence |
|---|---|---|---|
| R01 | Native Windows and Ubuntu, CPU offline, no mandatory external services | A1,F1,F3 | Installed-wheel clean-platform network-denied execution |
| R02 | Typed domain model, dimensions, immutable revisions and replayable results | A2,A3,A5 | Schema and validation tests, canonical fingerprints, migration and fault tests |
| R03 | Population models and stable deterministic integration | B1–B5 | Closed forms, independent reference solutions, invariant and refinement tests |
| R04 | Reaction networks and kinetic/stochastic interpretation | C1–C5 | Stoichiometry, integer state, rate and conservation fixtures, distribution tests |
| R05 | Abstract regulation and epidemiology teaching, explicit scope | D1–D5 | Truth-table enumeration, conserved compartments, hypothesis and scope tests |
| R06 | Real browser editor, editable gallery, comparison views | E1,E2,E5 | Browser tests exercising computations and persistence |
| R07 | Accurate scientific exports, animation and MP4 | E3,E4 | Semantic inspection, frame manifests, ffprobe and caption checks |
| R08 | Shared SDK and CLI, portable exchange | A4,F2 | Installed-wheel parity and validated exchange fixtures |
| R09 | Independent mathematical assurance and adversarial tests | B5,C5,D5,F3,F5 | Reference harness, counterexamples, property-based and fault tests |
| R10 | Honest performance, reproducibility, licensing and data provenance | A1,F1,F4,F5 | Raw observations, environment locks, SBOM, artifact hashes |
| R11 | Advanced extensions are individually qualified | G–L | Scoped scientific tests and integrated release evidence |
| R12 | Integration without duplication | F2,K,L | Neutral format tests and native adapter qualifications where available |

States OPEN, VERIFIED, PARTIAL, UNVERIFIED, FAILED, N/A with rationale. Claims for speed, installation, native compatibility, numerical correctness of application, user interface and solver integrations remain UNVERIFIED until real evidence exists. Reference scripts herein exercise analytic expectations and library behavior only; they do not prove the future engine correct. Independent testing means a different mathematical representation, hand-computed fixture, separately authored oracle or genuinely independent solver family, not a second wrapper around the same calculation. No external runtime or multiple autonomous agents are claimed; requested frameworks guide the specification and assurance discipline. OmO native fallback applies (no real OmO execution demonstrated). Do not alter any framework.

### 1.3 Decision register and non-goals

AD01: Python 3.11/3.12 x86-64 initial support; choose reproducible compatible versions via clean OS tests, not speculative latest pins. AD02: SciPy `solve_ivp`, NumPy and bounded declarative model compiler; use explicit RK45, DOP853 and Radau/BDF routes, no novel integrator. AD03: a local browser application with static bundled UI, FastAPI loopback only, process-isolated jobs and no required Node build. AD04: immutable JSON projects and NPZ+JSON result bundles; no pickle and no hidden execution of scripts. AD05: float64 is the CPU reference, integer counts are signed int64 checked for overflow, reproducibility defined per platform/lock/seed; cross-platform comparisons are numerical not byte-identical. AD06: fixed volume and well-mixed systems in A–F; variable volumes, arbitrary events and full SBML features are not supported initially. AD07: only safe finite declarative rate families; no arbitrary Python evaluation, remote callbacks or downloadable models executed without consent. AD08: dimensionless epidemiology teaching examples, aggregate states; no clinical decisions, real outbreak fitting or pathogen-specific optimization. AD09: core stochastic engine limited to well-defined discrete mass-action reaction channels; no silent reuse of ODE concentration rate as stochastic propensity. AD10: license proposal Apache-2.0 for original work, subject to owner approval and transitive review. AD11: neutral ecosystem contracts until actual consuming repo format is inspected. AD12: MP4 requires separately installed FFmpeg/ffprobe; computation and other exports must work without them. Review all decisions if the actual repository has incompatible conventions.

Non-goals: organism-wide predictive digital twins, medical diagnosis or dosing, molecular dynamics or structure prediction, genomic sequence processing, sequence engineering, clinical epidemiology, geospatial surveillance, pathogen parameter inference, wet-lab instructions, automatic biological discovery claims, whole-cell simulation, exhaustive SBML conformance, computational fluid dynamics, molecular chemistry, distributed data platform, generic spreadsheet, full Bayesian suite, and reimplementation of AetherLife. Research workflows should never imply empirical validation without an appropriate dataset and documented applicability. Models of hypothetical phenomena should be identified as such even when equations are standard.

## 2. Open-source assessment and ecosystem overlap

Read-only repository inspection on 2026-12-04 (README blob IDs, not proof of CI or source audit):

- [AetherLife](https://github.com/SaridakisStamatisChristos/AetherLife/blob/main/README.md), blob `fd9921f4bb59f7c8866c8c45ac6a69149845e85b`: describes nine simulation model IDs including cellular automata, Lenia, SmoothLife, Gray–Scott reaction diffusion, boids, spatial ecology, genetics and evolution. Already provides deterministic configurations, matched-seed comparisons and cinema. AetherBio must not create another agent-based ecology/evolution or Gray–Scott engine. It owns well-mixed population equations, explicit reaction stoichiometry and mathematical biological inference; AetherLife owns spatial artificial worlds and agent dynamics. Compare aggregate observations via export, not substitute individual agent model semantics.
- [AetherMathStudio](https://github.com/SaridakisStamatisChristos/AetherMathStudio/blob/main/README.md), blob `94fe02105a8894d8d263d6b2aa25d944de7a403c`: existing mathematical scenes, ODE integration and rendering. Bio owns units, biological state types, networks, domain validation, experimental semantics and verification. Exchange numerical curves and scene descriptions. Do not require MathStudio to solve ODEs or duplicate its broad math authoring.
- [AetherScholar](https://github.com/SaridakisStamatisChristos/Aetherscholar-/blob/main/README.md), blob `cc6fcabb87811499c070bb6acc12594899ddab4d`: local research and evidence pipeline. Bio supplies a result packet and evidence references, not bibliographic ingestion, screening, claim adjudication or AI drafting.
- AetherBio, AetherMolecule, AetherStatistics, AetherGraph and AetherGrid README requests returned 404. This means inaccessible at queried paths, not proven absent. AetherMolecule should own chemical structures and molecular descriptors, AetherStatistics should own inference and diagnostics, AetherGraph should own generic topology analysis and AetherGrid should own data authoring and tables, subject to verifying actual APIs. The AetherOptimization and AetherNumerics handoffs define intended reusable solver surfaces, not verified packages. No code modifications to any repo.

### 2.1 Alternatives and selection

| Component | Candidate | Decision and reason | Admission gate |
|---|---|---|---|
| Deterministic integration | SciPy, libRoadRunner, COPASI | SciPy core for explicit bounded equations; external engines for standards and stiff-model differential tests | Analytic references, explicit tolerance and failure handling |
| Stoichiometry | NumPy/SciPy sparse, SymPy | NumPy core and exact small rational nullspace oracle; SymPy optional for bounded algebra | Rank threshold report, independent integer conservation |
| Stochastic | Small Gillespie direct-method implementation, GillesPy2 | Direct reference algorithm small enough to audit; GillesPy2 optional comparison, GPL-3 licensing review before distribution | Distributional validation, no fake trajectory equality |
| Model formats | python-libSBML, SED-ML/OMEX tooling | Use standard parser and bounded subset in G, not custom XML semantics | Supported feature inventory, explicit rejection, independent reference simulator |
| Constraint-based metabolism | SciPy HiGHS, COBRApy | Generic LP formulation in I; COBRApy optional backend; restrict examples to synthetic benign networks | Mass balance, bounds, objective and alternative optima verified |
| Graph layout | NetworkX, static JS SVG/Canvas, Cytoscape.js | NetworkX small layouts, bundled JS renderer or licensed pinned Cytoscape | Deterministic coordinate records, stable IDs, edge provenance |
| Visualization | Matplotlib Agg/SVG, browser Canvas/SVG | Server-side authoritative static export and same data consumed by interactive chart | Axis/units/data parity, no hidden smoothing |
| Calibration | SciPy least_squares, AetherStatistics/Optimization | SciPy bounded synthetic fits in J, delegate more advanced inference when actual SDK is qualified | Residuals, bounds, identifiability and holdout checks |

External applications COPASI, CellDesigner, Tellurium/RoadRunner, BioNetGen, VCell, COBRApy and dedicated R/Python epidemiology tools are mature and should not be replicated wholesale. AetherBio differentiates through a small portable model contract, interoperable evidence bundles, reproducible editable experiments and integration with the existing Aether visual ecosystem. Review upstream licenses including transitive native libraries before bundling. GillesPy2 is GPL-3 per upstream documentation; keep optional, separately installed and evaluate distribution implications. Do not claim that a process boundary automatically resolves license obligations. Model-file data licenses are independent of software licenses. Never scrape or redistribute BioModels entries without verifying the specific model license and applicable restrictions; advanced examples remain curated synthetic cases unless explicitly approved.

Sources consulted: SciPy `solve_ivp` reference (https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html); SBML Level 3 specifications (https://sbml.org/documents/specifications/); libSBML project (https://sbml.org/software/libsbml/); COMBINE standards (https://co.mbine.org/standards/); GillesPy2 documentation (https://stochss.github.io/GillesPy2/). Additional upstream candidates to inspect at implementation: https://cobrapy.readthedocs.io/ , https://libroadrunner.readthedocs.io/ , https://copasi.org/ , https://www.ebi.ac.uk/biomodels/ . These links establish design direction, not runtime compatibility or comprehensive license clearance.

## 3. Architecture and operational model

```mermaid
flowchart TD
  U[Browser studio] --> API[Loopback API]
  C[CLI] --> S[Python SDK]
  API --> S
  S --> V[Validated immutable project + unit checker]
  V --> P[Compiled typed model and experiment plan]
  P --> J[Bounded local worker]
  J --> O[ODE / analytic models]
  J --> R[Reaction network / direct SSA]
  J --> B[Boolean / compartment models]
  O --> Q[Diagnostics and invariant checks]
  R --> Q
  B --> Q
  Q --> A[Immutable result bundle]
  A --> X[Plots, animation, data, evidence packet]
  A --> I[Neutral ecosystem adapters]
```

The pure core has no FastAPI, renderer or filesystem dependency. A compiler accepts only validated schema objects and emits an immutable state ordering, numeric constants, stoichiometric matrix, evaluator closures and declared invariant descriptors. Kernels accept arrays and frozen solver settings and produce typed results; they do not parse paths or modify the caller's state. The service layer allocates run IDs and file locations, owns cancellation, hashes and output transactions. UI and CLI share SDK commands and result semantics. No browser-side scientific calculation treated as authoritative. The browser may compute previews of drag layout or formatting, never alter topology or numeric results outside the validated API.

### 3.1 Repository tree (normative module ownership)

```text
AetherBio/
  pyproject.toml                 # package, extras, console entry
  requirements/                  # per-platform constraints and hashes
  LICENSE, THIRD_PARTY_NOTICES.md, README.md, AGENTS.md, CLAUDE.md
  src/aetherbio/
    __init__.py, cli.py, sdk.py, errors.py
    schema/                     # projects, experiments, results, exchange
    core/                       # unit registry, validation, hashes, compiler
    models/                     # population, reactions, regulation, compartments
    solvers/                    # scipy_adapter, analytic, ssa, boolean
    analysis/                   # invariants, equilibria, sweeps, ensemble
    storage/                    # atomic project revisions and run bundles
    jobs/                       # worker entry, queue, cancellation and progress
    render/                     # plot spec, static renderer, frames and video
    studio/                     # API and vendored static assets
    interchange/                # csv, neutral packet; advanced standards adapters
    examples/                   # packaged editable JSON models and experiments
  schemas/                      # published JSON Schema and migration fixtures
  tests/{unit,reference,property,adversarial,integration,browser,packaging}/
  verification/                 # independently authored fixtures/harness and ledger
  benchmarks/{plans,fixtures}/  # deterministic generators and workloads
  scripts/{install.ps1,install.sh,aetherbio.ps1,aetherbio.sh}
  docs/{architecture,scientific-contracts,models,api,install,verification,licenses,expansion}.md
  .github/workflows/{ci,release,optional-backends}.yml
```

Do not create advanced empty modules solely to advertise features. Add modules only when implementation starts. Explicit import direction: schema/core → models/solvers → analysis → SDK → CLI/API; storage and render called via SDK; no circular imports and no optional backend imports in core initialization. `doctor` returns availability by capability and reason, including missing binaries. Optional adapters register only after an import and a minimal numerical probe. Main application remains usable if an optional adapter fails.

### 3.2 State, data and job safety

Each project has immutable revision hash and mutable current pointer. Save requires expected previous revision, otherwise HTTP 409 / SDK conflict. Use same-directory temporary file, fsync where supported, `os.replace` pointer only after payload hashes verify, never overwrite completed result. Canonical serialization uses UTF-8 sorted keys, finite JSON numerics, normalized order where order is nonsemantic, explicit ordered arrays where semantic. Hash canonical model and experiment, raw imported bytes, solver configuration, seed streams, data schema version, dependency lock digest and application revision; do not claim cryptographic signature unless signed. Time stamps are metadata, not content equivalence. Scientific fingerprints exclude UI layout and creation timestamps; presentation fingerprints include them. Store source documents/IDs as references with rights declarations, not guaranteed true measurements.

A job state machine QUEUED → RUNNING → SUCCEEDED/FAILED/CANCELLED; optional CANCELLING intermediate. A worker launched with portable multiprocessing spawn or a CLI subprocess cannot mutate another revision. Limit CPU concurrency default 1, queue length 8, bounded memory/evaluation/time/output budgets. Worker stages under a new run directory; parent validates result and publishes completion marker last. Cancel requests are idempotent and prevent late successful publication if accepted before terminal commit; completed jobs are immutable. If numerical solver cannot cooperate promptly, terminate the child after grace period and mark any staged output incomplete. A partial trajectory carries terminal time and reason; never enters successful ensemble statistics automatically. Restart scans staged jobs, marks or quarantines interrupted runs, does not resume a SciPy integrator at a guessed internal state. Exact continuation requires a qualified checkpoint including sufficient solver/RNG state; otherwise rerun from initial configuration.

## 4. Mathematical foundations and scientific contracts

The contract IDs below are normative. Apply the same domain restrictions on CLI, SDK, API, model import and browser edits. A numerical solver's success flag alone cannot satisfy the contract. Every result includes diagnostic status, tolerance and the model assumptions used. Domain failures return explicit errors; unknown values are null with a reason rather than fabricated zeros. All dimensional quantities use a canonical internal unit conversion before arithmetic and carry original display units. Dimensionless models must not be relabeled with physical units without a specified scaling.

### M01 — Quantities, units, identities and state ordering

Time uses seconds internally for physical models, and one explicitly defined dimensionless time unit for abstract models. Accept `s`, `min`, `h`, `day` for time, with exact multipliers; counts use unit `count`, amount uses mol, concentration mol/L, volume L. Rates and rate constants have dimensions derived from model family. For initial fixed-volume models use a dimensional vector (amount, volume, time) plus separately typed count and dimensionless states. Counts are not silently equivalent to amounts. Avogadro constant is exactly 6.02214076e23 mol^-1, but conversion from concentration times volume to discrete count is not implicit; a user must provide integer initial counts in the stochastic model. Positive volume and finite values are required. State ID is stable and unique within model; display name is not an identifier. A change in model mode cannot reinterpret the numerical contents of initial values. Boolean states are strictly 0/1 (reject arbitrary integers or strings); population deterministic values can be real-valued expectations, not necessarily whole individuals.

Keep conversion factors in a versioned registry. A rate with incompatible dimensions is rejected rather than normalized by guess. Negative inputs rejected for amounts, concentrations, counts and physically constrained parameters. Signed quantities such as net rate, log-growth estimate, Jacobian eigenvalues, residual and certain model parameters may legitimately be negative if the family declares it. JSON must reject NaN/Infinity; numerical results with overflow or non-finite intermediate values terminate with diagnostic. Canonical arrays have declared axis order, dtype and unit metadata. Exact integer arithmetic checks are performed before casting or overflow-prone multiplication, especially reactant count falling factorials.

### M02 — Deterministic models, time and error control

Write y'(t)=f(t,y;theta), y(t0)=y0, time grid t_i strictly increasing except a singleton t0 valid as no-evolution experiment. A–F supports autonomous models, with optional piecewise-constant parameter schedules only at declared times added in H. SciPy `solve_ivp` default RK45; offer DOP853 and implicit Radau/BDF with explicitly selected tolerances, no hidden switch. Default relative tolerance 1e-8, per-component absolute tolerance 1e-10 times a declared reference scale (not inferred from final outputs), configurable bounds 1e-12 ≤ rtol ≤ 1e-3; record actual values. Avoid asserting numerical error exactly equals local tolerance; use analytic comparisons, invariants, refinement and convergence diagnostics. Record number of RHS and Jacobian evaluations and solver termination. `t_eval` selects output times; it does not force the solver's internal steps or determine the step size. Do not equate reported samples with accepted steps. A single initial value produces an explicit t0 result without unnecessary integration. Set max_step when a fixture needs event resolution or stiffness study; reject zero or invalid settings. A–F model validity may be restricted to finite bounds stated per family; overflow is not a successful trajectory. Validation checks shape, parameter domains, nonnegative state constraints, finite trajectory and any declared conserved relation. Small negative values within the documented absolute bound receive a warning and are preserved in raw results; no silent clipping, no normalizing the conserved population after each step. Severe violations fail the run. For higher assurance, compare tighter tolerance and/or independent method and include time-grid interpolation limitations.

### M03 — Population equations and equilibria

Exponential: dN/dt=rN, N(t)=N0 exp(rt), with finite r (negative decay valid), N0≥0. Logistic: dN/dt=rN(1−N/K), r≥0, K>0, N0≥0. If N0=0, remain zero; otherwise N(t)=K/[1+(K/N0−1)exp(−rt)] for elapsed nonnegative time. For r=0 all initial states are equilibria; for r>0 N=0 unstable and N=K locally asymptotically stable. Never classify N0=0 as converging to K. Handle N0>K correctly (decreases toward K), and reject overflow or use stable formula in extreme ratios. Plot f(N), phase line, equilibria and time series. At equilibrium f=0; local stability from derivative if nonzero, marginal/undetermined otherwise. Do not infer global behavior from one Jacobian.

Lotka–Volterra: x'=alpha x−beta xy, y'=delta xy−gamma y, nonnegative state, positive coefficients for interior equilibrium (gamma/delta,alpha/beta). For strictly positive trajectories the first integral delta x−gamma ln x+beta y−alpha ln y is constant, up to arbitrary fixed units for logs (normalize x and y to references). Boundary states require distinct invariant treatment, never compute log(0). The interior Jacobian has imaginary conjugate eigenvalues ±i sqrt(alpha gamma); linearization alone is inconclusive for nonlinear stability, the invariant supports closed orbits in the ideal positive model. Do not call these attractors. Logistic prey variant and two-species competition are separate model families. Competition x'=r_x x(1−(x+a_xy y)/K_x), y'=r_y y(1−(y+a_yx x)/K_y), r≥0,K>0,a≥0. Multiple equilibria or a continuum may exist; singular linear equations cannot generate an invented unique equilibrium. Distinguish invasion condition at an axis equilibrium from empirically observed species behavior. Include two-state linear transfer with equal-and-opposite terms as a positive, conservative analytic fixture.

### M04 — Stoichiometric matrix and deterministic reaction rates

For m species and n reactions define reactant matrix A and product matrix B with nonnegative integer entries; S=B−A (m×n) in stable species/reaction order. A reaction channel is directed with its own nonnegative forward rate; a reversible reaction becomes two distinct channels with IDs, not negative propensities. Fixed-volume concentration model: dc/dt=S v(c). Rate law for elementary mass action is v_j=k_j product_i c_i^Aij; k units (concentration)^(1−sum Aij)/time. Source/sink channels allowed when empty reactant or product sets explicitly present; invariant detection must not assume closed chemistry. Catalyst on both sides cancels from S but remains in rate exponents; preserve reactant/product incidence for diagrams. A–F zero-, first- and second-order (including identical reactants) channels; higher order rejected until declared supported. Concentration mass-action `2A -> B` uses event rate k[A]^2 and consumption −2k[A]^2; rate of A disappearance is not event rate. Rates for distinct species include the product, no factor of 2. Continuous and discrete rate laws are separate.

Enzyme saturation teaching law v=Vmax c/(Km+c), Km>0, Vmax≥0, state c≥0; if c=0, v=0. May model a single abstract substrate-to-product conversion preserving total amount, without representing explicit enzyme dynamics. Vmax concentration/time, Km concentration. This phenomenological deterministic rate is not a microscopic propensity; reject SSA mode unless an independently validated discrete mechanism is specified. Implement first-order reversible transfer with two rates k1 a and k2 b, a+b constant, equilibrium a*=k2(a0+b0)/(k1+k2) when sum positive. Analytic reference a(t)=a*+(a0−a*)exp[−(k1+k2)t]. For k1+k2=0 state fixed and equilibrium nonunique. Compare computed S times rate vector against an independently coded channel-by-channel update in small tests. For fixed-volume models amount conservation follows concentration conservation times volume; changing volume requires additional terms and is not supported in core.

### M05 — Conservation, steady states and Jacobian

If l^T S=0 then l^T c(t)=l^T c0 for all deterministic trajectories under stated fixed-volume assumptions; for integer-count trajectories l^T n is exactly unchanged after every reaction event for integer l. Compute numerical left nullspace via SVD with documented rank threshold `max(m,n)*eps*s_max` or explicit tolerance; return basis vectors, residuals and rank. A numerical nullspace basis is not an exact chemical mass formula; label it algebraic invariant. For small integer S use rational elimination or independently supplied integer vector for exact proof, deferred general exact symbolic basis to H. Do not claim conservation of total concentration if column sums are nonzero. Report normalized drift using max(initial magnitude, declared nonzero scale) and absolute residual in natural units. Include open-network counterexample and disconnected systems. Stoichiometric zero rows are stable identities not automatically removable.

A steady state satisfies f(y*)=0 within independent scaled residual; one solver candidate is not uniqueness evidence. Initial families use analytic solutions and bounded small root solves only in advanced H. Stability criteria for smooth autonomous ODE equilibrium: all eigenvalues of Jacobian strictly negative real part implies local asymptotic stability; positive real part implies instability; zero real part (within explicit numerical threshold) inconclusive. Conserved quantities introduce neutral eigenvalues; report full and reduced tangent-space classification only if reduction is explicitly constructed and verified. Do not label arbitrary late-time sample as a steady state. Use central differences scaled by state magnitude where interior; one-sided or analytic derivatives at boundaries; record finite-difference step and compare analytic fixtures. Never compute an eigenvalue chart for an invalid equilibrium without marking as candidate.

### M06 — Stochastic direct method (generic benign reaction networks)

Continuous-time Markov jump model: state n in nonnegative integers; transition n→n+S_j with propensity a_j(n)≥0, zero when insufficient reactants. Initial A–F permits time-homogeneous discrete mass action with explicit count-mode coefficients c_j: a_j(n)=c_j product_i binom(n_i,Aij), propensity unit events/time; reject malformed negative coefficients, fractional counts, arbitrary rate expressions and unsupported nonlinear phenomenology. For `2A` the factor is n(n−1)/2; do not insert an extra factor or silently convert deterministic k. A coefficient labeled count-mode remains distinct from concentration-mode. Deriving a macroscopic limit requires specified volume and convention; advanced H may explain it but must not auto-convert. Total a0=sum a_j. If zero, state absorbing (record unchanged at remaining observations). If positive, draw u1 in (0,1] and u2 in [0,1), waiting time −ln(u1)/a0; use a random primitive with finite positive waiting-time guard for floating-point underflow, overflow or zero waiting. Select first strictly positive cumulative bin exceeding u2*a0, with rounding guard not selecting zero-propensity channel. Apply complete integer update after verifying reactant feasibility and overflow, increment event count, record event time monotonic. If next event after final time, do not apply it. Right-continuous state observation: event exactly at a requested time applies before sampling; coincident due to numerical resolution is diagnosed, not arbitrarily ordered. Event/time/evaluation budgets enforced; budget exhausted gives partial failed run, not successful absorption. Record bit-generator, seed and stream ID. For pure death with initial N, first-order rate k, N(t)~Binomial(N,e^(−kt)); expected mean Np and variance Np(1−p). For a single reversible two-state molecule equilibrium occupation probability follows analytic Markov solution. Verify via finite enumeration or independent probability generator; trajectories from different implementations need not match seed-for-seed, only distribution and invariant agreement. Do not use global RNG or pretend fixed seed guarantees cross-library identity.

### M07 — Abstract regulatory systems

A–F supports an explicitly dimensionless, non-organism-specific Hill response h_plus(x)=x^n/(K^n+x^n), h_minus=1−h_plus, x≥0,K>0,n≥1 finite. Calculate using stable log ratio/sigmoid or direct stable branch, h_plus(0)=0. No claim that these are measured parameters; Hill coefficient is phenomenological not number of binding sites by default. Simple negative feedback x'=a h_minus(x)−b x with a≥0,b>0; derivative strictly negative in interior (for n≥1), unique nonnegative root for a>0, stable; a=0 root at 0. For a=b=K=1,n=1, root (sqrt(5)−1)/2. Test monotonicity and half activation, not sequence design. Regulatory influence edge signs are separate from reaction flow arrows; activating and inhibitory terms must be distinguished. Optional two-variable abstract feedback example uses fixed benign educational family, no real genetic targets. Boolean network stores nodes with ordered inputs and explicit bounded truth table (max 8 inputs each, 2^k entries); synchronous update reads previous full vector, commits simultaneously. Explicit initial state; zero-input node constant. Attractor detection by visited tuple → first index; transient and period exact within state/event cap, no attractor conclusion if cap reached. For x'=not x and y'=x (discrete tick), verify period 2 after transient. Asynchronous update is a different model and not core. No arbitrary rule strings or code execution.

### M08 — Hypothetical compartment models

For a closed abstract population S+I+R=N>0, constant nonnegative parameters beta and gamma, S'=-beta SI/N, I'=beta SI/N−gamma I, R'=gamma I. SIR and SEIR models are illustrative population mathematics. SEIR adds E with transition S→E, E→I at sigma E, I→R; conserved total S+E+I+R. Use same unit for each population compartment, beta/gamma/sigma time^-1. Frequency-dependent form explicitly stated; density-dependent contact is not silently selected. Validate initial nonnegative states and total, permit I0=0 (no infection) and beta=0 (independent decay). gamma=0: ratio beta/gamma undefined, not reported as finite reproduction number. For positive gamma, beta/gamma is a dimensionless threshold in homogeneous fully susceptible SIR assumptions, not an estimate of actual pathogens; SEIR threshold in the stated simple fully susceptible model only when sigma>0 and gamma>0, not for degenerate cases. No disease-specific labels, geographic outbreak import, operational forecasts, interventions or optimization of transmissibility. Report model conservation, initial derivative signs and peak measured over sampled time (unless separately bracketed with an event, do not call it exact peak). AetherBio does not infer a real population's disease parameters. The no-transmission fixture has I(t)=I0 exp(−gamma t), R(t)=R0+I0(1−exp(−gamma t)), S constant. A gamma=0 fixture preserves S+I, R constant. For SEIR no progression sigma=0 keeps I declining by gamma independent of exposure; do not divide by zero. Plot uncertainty only if explicitly derived from declared synthetic distribution; not a confidence interval of real epidemic observations.

### M09 — Sweeps, replicates and numerical evidence

A sweep changes one or two declared parameters over explicit finite list, Cartesian product stable order, unique IDs; no hidden random perturbation or optimization. Limits core max 200 runs per plan, default 20; each run has independent configuration and result. For stochastic replicates derive named `SeedSequence` child streams from root entropy and stable case/replicate integer IDs; ordering and parallel scheduling do not change streams. Freeze algorithm and NumPy version; replay exact within qualified version. Summary at common specified times: number successful/failed/cancelled, sample mean and sample SD ddof=1 when n≥2, quantiles with declared interpolation method; missing data never silently dropped. Sample quantile bands are empirical spread, not confidence bands for mean, and no inferred biological uncertainty. Compare deterministic vs stochastic expectations only with explicitly compatible models (first-order death supports count expectation ODE), not arbitrary mass-action concentration/SSA equivalence. Numerical diagnostics include nonnegative violation count, max conservation error, solver tolerances, failure reasons, ensemble sample sizes, initial and final time, model hashes. Numerical evidence can be compared across method families on same grid; no claim that agreement proves correct physical model. Separate input uncertainty, stochastic variation and numerical error. Research results include effect of tolerance tightening; no confidence conclusions from two trajectories.

### M10 — Advanced analysis and constrained metabolism

G–L optional scope. H adds structural rank, exact rational invariants, bounded steady states, stiffness comparison, piecewise schedules and optional generic SSA reference backend. A model event cannot silently mutate parameters in a completed run; scheduled boundaries split integration exactly and preserve right-continuous state/parameter conventions; no arbitrary SBML events until qualified. I introduces synthetic constraint-based metabolic network with steady S v=0, finite or explicitly unbounded lower/upper flux bounds, objective maximize c^T v via `linprog(-c, A_eq=S, b_eq=0, bounds=...)`. This is a linear algebra/optimization abstraction, not kinetic prediction, pathogen growth enhancement or organism engineering. Recompute mass balance, bound violation and objective from original model; do not infer unique flux if multiple optimal solutions. Flux variability analysis min/max each selected flux subject to fixed optimum within documented tolerance; report unbounded/infeasible separately. A simple synthetic flow with uptake cap 10 and two alternative sinks has optimum total sink 10, each sink can range 0..10. Verify by hand, primal residual and alternative optimum counterexample. No gap filling, strain design, gene knockout optimization, production yield optimization of hazardous agents, real organism-specific engineering objectives. COBRApy optional for reading a bounded synthetic FBC subset; native validation and license/provenance gates required.

J adds bounded calibration only on benign mathematical synthetic growth and reversible-transfer data. Least squares residual r_i=(model(t_i)−observed_i)/sigma_i when sigma explicitly positive; unknown sigma implies unweighted fit, not invented noise variance. Preserve observed time, units and missingness; reject unsorted or ambiguous duplicate times unless explicit replicate semantics. Use training/holdout split predetermined; report fitted parameter bounds, residual/Jacobian conditioning, initial guess, failures and profile or bootstrap intervals with assumptions. Fit does not identify a unique mechanism. Structural non-identifiability example y'=-(k1+k2)y: data determine sum, not separate rates, show ridge. No general automatic calibration of real biological hazards; keep scope to benign abstract examples. K links neutral data and evidence bundles to other engines. L adds resource limits, sparse kinetics and qualified parallel execution; accelerator validation must preserve model semantics and numerical accuracy, not claim bit-for-bit floating equality across architectures.

## 5. Data and API contracts

### 5.1 Project schema

Normative public schema JSON Schema Draft 2020-12 (publish actual validated version at implementation). Discriminated union by `family`; strict unknown field rejection except namespaced `extensions` preserved inert. Model edits increment revision; schema version independent of package version. Example core reaction model (concentration mode) below is editable synthetic demonstration, no biological organism asserted.

```json
{
  "schema":"aetherbio.project/v1", "project_id":"transfer-demo", "title":"Reversible transfer",
  "model":{
    "family":"reaction_network", "mode":"concentration", "time_unit":"s",
    "compartments":[{"id":"well","volume":1.0,"unit":"L"}],
    "species":[{"id":"A","compartment":"well","initial":2.0,"unit":"mol/L"},
               {"id":"B","compartment":"well","initial":0.0,"unit":"mol/L"}],
    "reactions":[
      {"id":"forward","reactants":{"A":1},"products":{"B":1},"rate":{"kind":"mass_action","k":0.4,"unit":"s^-1"}},
      {"id":"reverse","reactants":{"B":1},"products":{"A":1},"rate":{"kind":"mass_action","k":0.1,"unit":"s^-1"}}
    ]
  },
  "experiment":{"kind":"trajectory","method":"DOP853","t0":0,"t_end":10,"samples":101,"rtol":1e-8,"atol_scale":1e-10},
  "provenance":{"origin":"synthetic_teaching","assumptions":["well mixed","fixed volume"],"source_refs":[]},
  "view":{"theme":"scientific-light","panels":["network","trajectory","diagnostics"]}
}
```

IDs UTF-8 bounded 1–64 chars, safe ASCII tokens for file IDs, labels can be Unicode escaped. Model families `exponential`, `logistic`, `lotka_volterra`, `competition`, `reaction_network`, `hill_feedback`, `boolean_network`, `sir_teaching`, `seir_teaching`. Population and compartment parameter schema use typed ID/value/unit triples; domain checks beyond JSON Schema in pure validator. `reaction_network` core allows exactly one fixed compartment; cross-compartment reactions invalid until G. `mode=count` requires explicit `count_mass_action` rate kind and int64 initial values; deterministic mode cannot choose SSA; count mode cannot choose ODE, except explicit separate comparison project with count expectation law. A–F experiments `trajectory`, `sweep`, `replicates`; Boolean uses integer ticks and no ODE tolerance; solver-specific config discriminated union. `samples` defines inclusive linspace endpoints; when t0=t_end samples must be 1. Explicit time array alternative, never both. Reject duplicate IDs, dangling endpoints, unsafe Unicode path names, malformed shapes and negative counts. Limits initial 256 species, 512 channels, 100000 sampled rows total per single run, max 200 plan cases, 10^6 reaction events default cap; model budget can be lowered. Budget exhaustion explicit. No arbitrary formula evaluator in v1.0; choose typed model/rate families instead of strings.

### 5.2 Result schema and exchange

Result directory contains `result.json`, `arrays.npz`, optional `events.csv`, `diagnostics.json`, `manifest.json`, `COMPLETE` on terminal publication. `result.json`: schema `aetherbio.result/v1`, run_id, parent project revision, model hash, experiment hash, solver ID and version, parameter snapshot, unit registry version, axis descriptions, status, start/end requested and reached, RNG info, diagnostics references, failed reasons, artifact manifest. Array keys `time`, `states`, `rates` (if available), `invariant_residuals`, `observations` (if separately declared), `valid_mask` if partial; shape time×state and time×reaction, Boolean ticks separate; no object arrays; `np.load(allow_pickle=False)`. NPZ zip resource limits before opening. Empty values use mask or JSON null with reason, not fake zero. CSV long form `run_id,time,state_id,value,unit,valid`, deterministic row order; wide CSV optional only if explicit unique column mapping sidecar. SSA event records `event_index,time,reaction_id` and optional state snapshot with budget; never manufacture events from interpolated samples. All hashes verified on read, warn if missing provenance, refuse corrupt bundle. `bio.exchange/v1`: `producer`, `schema`, `content_sha256`, `source_model_hash`, `units`, `array_descriptors`, `provenance`, `artifact_paths`, `assumptions`, `diagnostic_status`, `license`, `method`, `scope`. Relative paths within bundle, no traversal/symlinks and no remote URLs dereferenced by default. Import result as data, not executable configuration. Transfer native adapters must preserve semantics and report lossy transformations in a conversion report. Unknown receiving engine version = neutral exchange only, not compatible claim.

### 5.3 SDK and CLI

SDK public methods (type hints and docstrings required): `load_project(path)->Project`, `validate(project)->ValidationReport`, `compile_model(model)->CompiledModel`, `simulate(project, config=None, cancellation=None)->RunResult`, `run_plan(project, plan)->PlanResult`, `analyze(result, request)->AnalysisResult`, `save_revision(workspace, project, expected_revision)->Revision`, `open_result(path)->RunResult`, `render(result, PlotSpec, path)->ExportReceipt`, `animate(result, TimelineSpec, output)->ExportReceipt`, `exchange(result, target_format, destination)->ExportReceipt`. These are contracts, not implementations. Use typed immutable dataclasses or Pydantic with strict validation. Never hide global workspace, RNG or network state. Exceptions `ValidationError`, `UnsupportedFeature`, `ResourceLimit`, `NumericalFailure`, `RevisionConflict`, `ArtifactCorrupt`, `BackendUnavailable`, `Cancelled`; map to stable CLI exit codes 2 invalid, 3 unsupported/unavailable, 4 numerical, 5 resource/cancel, 6 I/O conflict/corruption. `doctor` returns 0 if core usable; missing optional FFmpeg reported, not core failure. `simulate` pure call returns result even if solver fails with diagnostic; CLI exits nonzero and preserves partial results if requested. No success on exception.

```
aetherbio doctor --json
aetherbio examples list
aetherbio new lab --template reversible-transfer
aetherbio validate lab/project.json
aetherbio run lab/project.json --out runs/transfer
aetherbio plan lab/project.json --plan lab/sweep.json --out runs/sweep
aetherbio analyze runs/transfer --kind conservation --out reports/conservation.json
aetherbio render runs/transfer --plot trajectory --format svg --out figures/transfer.svg
aetherbio animate runs/transfer --fps 30 --duration 10 --out films/transfer.mp4
aetherbio exchange runs/transfer --format neutral --out exchange/transfer
aetherbio serve --workspace lab --port 8772
```

Output dirs new by default; refuse overwrite, optional explicit `--replace` only for disposable preview files, never immutable run artifacts. `--json` stdout machine-readable; logs stderr; no ANSI in JSON. Absolute paths acceptable only for local CLI explicit selection, API cannot read arbitrary path. Document actual invocation from installed wheel and wrappers. SDK returns structured errors with field paths and diagnostic codes, no sensitive local absolute paths exposed via API.

### 5.4 Local API

`GET /api/v1/capabilities`, `/health/live`, `/health/ready`, `/examples`, `/projects`, `/projects/{id}/revisions/{rev}`, `/runs/{id}`, `/runs/{id}/arrays?field=...&start=...&limit=...`, `/jobs/{id}`, `/jobs/{id}/events?after=...`. `POST /api/v1/projects`, `/projects/{id}/revisions`, `/validate`, `/jobs`, `/jobs/{id}/cancel`, `/exports`, `/imports` (bounded upload). JSON request with strict schema and expected revision; 422 semantic validation, 409 conflicts, 413 too large, 429 queue full, 503 required backend unavailable. Limit list pages default 100 max 1000, avoid unbounded result serialization; arrays paginated with units and time alignment. `GET` no side effects; API accepts only local host/origin checks, random session token for mutations, no wildcard CORS; no server bind outside loopback default. Browser served same origin, no CDN. No multiuser auth, distributed job service or user data telemetry (not applicable for local single-user app). Localhost is not a trusted origin by itself; reject DNS rebinding Host header, cross-origin writes, script injections via labels and SVG, path traversal and archive bombs. Use content security policy and no inline eval. Require bounded upload, schema depth/size, CPU, RSS and output budgets; do not claim a sandbox for arbitrary third-party solver code.

## 6. Workstation design, visual and experiment contracts

The workstation is not a set of static dashboards. The initial browser interface must be capable of creating and editing each supported model family, running it, saving a revision, reopening it, and exporting an actual result. The application opens to an editable gallery with clear categories: population, reaction, regulatory, compartment and stochastic. Main workspace uses left navigation and model tree (20% width), central canvas/plots (55%), right inspector (25%), lower collapsible diagnostics timeline. On narrow screens the panels become tabs. Keyboard shortcuts for undo/redo, save, run, cancel, open and focus are discoverable and do not hijack input controls. All actions have accessible labels; keyboard navigation and visible focus are mandatory. Do not rely on red/green alone. Dark and light themes share quantitative colors, with colorblind-friendly palettes and distinct lines or symbols. Units, legend and model status remain readable at 1280×720 and at portrait export. Scientific errors are contextual, not a generic toast: locate the invalid field, display expected unit/domain and retain previous valid result until explicitly replaced.

Model canvas: nodes for state variables with stable IDs, rate-channel nodes for reactions (bipartite representation) and directed reactant/product incidence with stoichiometric labels; catalysts show both incidences. Regulatory edges separate signs with triangle activation and blunt inhibition, never confuse with mass flow. Population and compartment models show typed directed transfers only where valid. User can drag layout nodes without changing equations, add/edit/delete a channel through a validated form, inspect generated equation and stoichiometric column, highlight mass balance, and trace selected species across every plot. A reaction graph is not a causal inference graph. A visual link without a typed reaction has no computational meaning. Undo/redo model patches create revision-aware changes; undo after a concurrent stale tab save cannot silently revert another revision. Model form has typed units, numeric ranges and help for each family; display conversion never mutates canonical solver values.

Plots: time series with raw sample markers on demand, nonfinite/invalid masked segments separated, no default smoothing; phase portrait for 1D/2D selected states, normalized arrow lengths with magnitude legend, equilibrium markers distinguished from sampled trajectory; conservation residual on zero-centered axis with explicit tolerance; stoichiometric matrix heatmap with row/column labels, signs and zero distinguished; reaction-rate charts; exact event steps for SSA (right-continuous), empirical quantile ribbons across replicates labeled as empirical spread. For Boolean, discrete tick raster with 0/1 legend and exact period bracket. Population fraction versus absolute count selector changes axes and metadata, not underlying run. For hypothetical compartments display total population check and homogeneous-model assumption. No sensational rendering, actual pathogen images or real-world forecast narrative. Use computed curves, not fabricated artist illustrations. Multi-panel layouts support consistent axis scales and frozen axes for comparison. Add annotation text and legend options; export selected panel or full plate. A single SVG display representation or validated plot spec drives render parity; browser preview may use Canvas but authoritative static renderer uses same data, axes and styles. Pixel comparisons are secondary to semantic checks; validate plotted data samples and labels first.

Animation: timeline based on integer frame number f, presentation time f/fps. Map it to recorded simulation time through explicit monotone affine or keyframed function. For continuous models choose nearest recorded sample by default, optionally linear interpolation labeled presentation-only, never imply additional solver evaluation. For discrete/SSA states use previous recorded event/state, no interpolation of molecule counts or Boolean state. If only sample grid retained and exact events absent, display observation frames and label between-sample hold; do not claim event timing. Highlight a reaction only when actual logged event or explicit current rate display supports it, not fake moving molecules. Show running time, units and model names in footer. Allow camera pan/zoom, annotations, title cards and highlighted chart region without changing solver history. 1080p landscape and portrait, 30 fps default; 720p draft; static SVG/PNG plus numbered PNG frames. Use FFmpeg subprocess with literal args, no shell; `libx264` when available and licensed for user's environment, yuv420p, fixed resolution, CFR, exact frame count, output duration within one frame. Probe actual file with ffprobe, store version and command. No mandatory narration; optional audio supplied by user and qualified later. On missing FFmpeg return explicit backend unavailable and retain valid frames. Output directories staged and atomic, no accidental overwrite of completed artifact.

### 6.1 Initial editable gallery (all packaged with tests)

| ID | Template | Scientific outcome and editable controls |
|---|---|---|
| EX01 | exponential-decay | N0=10, r=-0.2, t=0..10; analytic comparison and semilog plot |
| EX02 | logistic-growth | N0=2, K=10, r=0.5; carrying-capacity and overshoot initial-state variants |
| EX03 | predator-prey | Abstract positive x,y, alpha=beta=delta=gamma=1; invariant and phase portrait |
| EX04 | competition | Two hypothetical species; capacities and symmetric interaction; equilibrium branches |
| EX05 | reversible-transfer | A=2, B=0, k1=.4, k2=.1; total conservation and analytic equilibrium |
| EX06 | catalyst-incidence | Abstract A+C→B+C; catalyst incidence remains despite zero net stoichiometry |
| EX07 | enzyme-saturation | Synthetic conversion, Vmax and Km, substrate/product trajectory and conservation |
| EX08 | open-network | Generic source and sink; total concentration not incorrectly conserved |
| EX09 | stochastic-decay | Initial count 20, generic death; seeded replicate mean/variance versus analytic law |
| EX10 | stochastic-transfer | Single abstract count moves between two states, exact integer total |
| EX11 | negative-feedback | Dimensionless Hill model, equilibrium and half activation |
| EX12 | boolean-clock | Two-node synchronous truth table, transient and period |
| EX13 | closed-compartments | Abstract SIR teaching, no-transmission analytic edge case; editable dimensionless parameters |
| EX14 | latent-compartments | Abstract SEIR teaching, total invariant and zero-progression edge case |
| EX15 | sweep-and-compare | Logistic carrying capacity and initial value sweep, archived immutable run results |
| EX16 | solver-tolerance | Reversible transfer solved with two methods/tolerances, residual and error table |

Every example includes explanation, editable parameters, model schema, unit or explicit dimensionless basis, reference assertion, preconfigured views and expected diagnostic behavior. All are synthetic/benign mathematical examples. Do not include real pathogen, organism-specific genetic design, clinical or biological optimization case studies. Gallery loads without network; each project starts as a distinct copy. Test that changing each example's designated parameter actually changes computed result, not a canned plot. Example assets versioned and hash checked on package install. Save initial and edited revision; demonstrate import and export. Advanced gallery additions must remain separate until campaign qualified and appear only when relevant optional capability available.

## 7. Campaign execution map

A–F is the initial functional release. G–L is staged research expansion, not advertised as part of the initial release. The sprint is a sequencing target: foundational models and kernel first, vertical CLI path next, UI and exports after scientific correctness, qualification last. Suggested first working day: A, B and C plus D's bounded families, with scoped tests immediately. Second working day: E and F, preserving all required numerical and cross-platform gates. If evidence does not close within two days, mark release blocked or partial and continue; no reduction of required functionality or test thresholds merely to meet time. Each package below is normative, depends on completed prerequisites and has a measurable acceptance gate. All gates are future implementation work unless explicitly identified as executed reference calculations in the appendix. Independent review must be performed on the actual revision; do not accept prose as verification.


### Campaign A — Foundation and scientific contracts

#### A1 — Repository and dependency baseline

**Dependencies:** None (root package).

**Implementation requirements:** Inspect target branch and repository conventions; record actual revision and existing tests. Select Python 3.11/3.12 and wheel-compatible NumPy, SciPy, NetworkX, Matplotlib, FastAPI, Pydantic and uvicorn; separate test and optional extras. Lock transitive versions by platform with hashes, verify SPDX notices, define offline wheelhouse workflow and a one-command install. No automatic dependency fetch after installation.

**Deliverables:** `pyproject.toml`, `requirements/`, `scripts bootstrap`, `docs/architecture.md`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Fresh native Windows and Ubuntu environments install core from pinned wheels; python -m aetherbio.cli doctor resolves imports; offline run with network denied; optional backend absence does not prevent core import; record locks and license inventory. Initial local scope before F1 packaging.

**Evidence status:** OPEN — implementation and observed qualification required.

#### A2 — Typed model and experiment schema

**Dependencies:** A1.

**Implementation requirements:** Implement discriminated model families and solver config types in M01–M09, strict validation with finite scalar checks, bounded size, stable unique IDs and canonical order. Include explicit count versus concentration mode and separate boolean ticks. Encode mutually exclusive sampling settings and time bounds. Provide JSON schemas, migration policy and field-level errors; unknown keys rejected except inert namespaced extensions.

**Deliverables:** `schema/`, `schemas/project-v1.json`, `tests/unit/test_schema.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Round-trip every EX01–EX16 schema; reject at least 30 malformed cases including duplicate IDs, NaN, bool-as-int, unsupported rate law, zero volume, negative count, dangling reaction, incompatible solver, repeated time; compare generated JSON Schema with runtime validators.

**Evidence status:** OPEN — implementation and observed qualification required.

#### A3 — Unit registry and model compiler

**Dependencies:** A2.

**Implementation requirements:** Implement dimensional registry for time, amount, concentration, volume, count and dimensionless states, canonical conversion and rate-law validation. Compile immutable state/reaction ordering, coefficient arrays, permitted evaluators and invariant metadata. Separate mathematical IDs from presentation labels. Do not execute arbitrary expressions. Prevent overflow or underflow causing invalid scientific states; enforce explicit mode transitions.

**Deliverables:** `core/units.py`, `core/compiler.py`, `tests/unit/test_units.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Equivalent second/minute models produce equivalent canonical derivatives and trajectories within tolerance; reject incompatible units and count/amount confusion. Permuting model declarations preserves ID-indexed outputs; compiler never mutates input; property tests on 100 valid and invalid small conversion cases.

**Evidence status:** OPEN — implementation and observed qualification required.

#### A4 — SDK, CLI and error vocabulary

**Dependencies:** A2, A3.

**Implementation requirements:** Implement validation, compilation, run and analysis dispatch interfaces with type hints, stable diagnostic codes and explicit unsupported status until feature implemented; CLI machine-readable JSON and stderr logs. Establish no-overwrite output behavior, readable help and example copy commands. Actual solver routes added by B–D; do not advertise unimplemented functions as available.

**Deliverables:** `sdk.py`, `cli.py`, `errors.py`, `tests/integration/test_cli.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Installed or editable package CLI validation matches SDK reports on 20 cases; invalid commands nonzero with expected code; no partial success on exceptions; no import of optional libraries; command help and doctor usable on both OSes.

**Evidence status:** OPEN — implementation and observed qualification required.

#### A5 — Immutable workspace, job and result contracts

**Dependencies:** A2, A4.

**Implementation requirements:** Implement revision hashes, expected-revision save, staging and atomic result manifests, immutable completed runs, portable process worker with queue and cancellation, run/resource budgets. Define typed result arrays, status and provenance. Guard unsafe paths, symlink escape, malformed NPZ, archive bombs, stale jobs and late publication. No pickle.

**Deliverables:** `storage/`, `jobs/`, `schemas/result-v1.json`, `tests/adversarial/test_workspace.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Tests: stale save 409-equivalent, interruption before pointer publication retains previous revision, corruption detected, cancelled worker cannot publish success, exact hash roundtrip; synthetic worker cancellation under five seconds on reference CI host; no filesystem escape on ten adversarial paths.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign B — Population dynamics and deterministic solvers

#### B1 — Deterministic ODE adapter and diagnostics

**Dependencies:** A3, A4, A5.

**Implementation requirements:** Implement solve_ivp routes RK45, DOP853, Radau and BDF with explicit options, per-state tolerance, strictly ordered samples and solver counters. Validate finite outputs, reached time and nonnegative domains; preserve small negatives as warnings, severe negatives fail. Handle t0-only run, solver exception and incomplete time. Do not equate t_eval with accepted solver steps.

**Deliverables:** `solvers/scipy_adapter.py`, `analysis/diagnostics.py`, `tests/reference/test_ode.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** EX01 analytic decay max absolute error ≤1e-6 for RK45 default; DOP853 ≤1e-7; two stiff linear-decay modes Radau/BDF within 1e-5; zero horizon one state; injected failure partial result not success; exact output shape and endpoints.

**Evidence status:** OPEN — implementation and observed qualification required.

#### B2 — Exponential and logistic families

**Dependencies:** B1.

**Implementation requirements:** Implement exponential and logistic model parameters, stable analytic functions and phase-line derivative/equilibria including zero state, above capacity and zero growth. UI metadata exposes units and assumptions, and SDK returns analytic overlay on actual samples. Detect nonfinite exponent and near-extreme ratio; reject invalid carrying capacity.

**Deliverables:** `models/population.py`, `examples/exponential-decay.json`, `examples/logistic-growth.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Compare all reference cases in M03 to closed forms at 101 samples; max error 1e-6 times max(1,K,N0); test N0=0, r=0, N0>K and negative exponential r; scaling time unit invariant; equilibrium classification correct for r=0 and r>0.

**Evidence status:** OPEN — implementation and observed qualification required.

#### B3 — Two-species dynamics and transfer

**Dependencies:** B1, B2.

**Implementation requirements:** Implement Lotka–Volterra and logistic competition models with positive/zero boundary states, analytic equilibria and normalized first integral where defined. Detect degenerate competition equilibrium matrix; classify local stability only where justified. Provide phase portraits and derivative vector fields on declared state bounds. Add conservative linear transfer as a reference helper shared by reaction tests.

**Deliverables:** `models/population.py`, `examples/predator-prey.json`, `examples/competition.json`, `tests/reference/test_population.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Positive LV trajectory invariant drift ≤1e-5 over t=0..10 at stated tolerances; imaginary equilibrium eigenvalues not labeled asymptotically stable; zero initial predator remains zero; symmetric singular competition reports continuum or nonunique; permutation of species with corresponding parameters maps trajectory.

**Evidence status:** OPEN — implementation and observed qualification required.

#### B4 — Steady-state and conservation diagnostics

**Dependencies:** B1, B3.

**Implementation requirements:** Implement analytic equilibria registry, residual checks and finite-difference Jacobian for bounded smooth interior states, one-sided at boundary or analytic derivative. Compute drift with declared scale; distinguish full-state neutral modes and inconclusive imaginary/zero real parts. Include diagnostics object consumable by all models.

**Deliverables:** `analysis/invariants.py`, `analysis/equilibria.py`, `tests/reference/test_diagnostics.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Check scalar logistic derivative at K and zero against analytic within 1e-6, LV imaginary roots to 1e-5, linear transfer invariant drift <1e-8 scaled; reject invalid equilibrium candidate and nonfinite eigenvalue; no stability claim from failed solver.

**Evidence status:** OPEN — implementation and observed qualification required.

#### B5 — Population verification and experiment vertical slice

**Dependencies:** B2, B3, B4, A5.

**Implementation requirements:** Write independent closed-form and limiting-case fixtures for all population families, Hypothesis tests for positivity, unit conversions and relabeling; test B1 numerical failures. Implement complete CLI run/analyze/export-neutral vertical slice before UI. Capture model inputs, output arrays and evidence linked to current revision.

**Deliverables:** `tests/reference/test_population_suite.py`, `docs/models.md`, `verification/B.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** At least 50 property examples per applicable property; EX01–EX04 run from installed entrypoint; compare SDK and CLI on identical grid; numerical reference groups pass without production-derived expected values; failed solver not accepted into results; all B acceptance evidence recorded.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign C — Biochemical reaction networks and stochastic simulation

#### C1 — Reaction topology and stoichiometry

**Dependencies:** A3, B1.

**Implementation requirements:** Compile separate reactant/product matrices, stable channel order, sparse-ready representation and S=B−A; preserve catalyst incidence and reversible reaction IDs, allow explicit source/sink. Enforce integer stoichiometry and max order. Render equation descriptors; no inference of reaction law from graph geometry.

**Deliverables:** `models/reactions.py`, `core/stoichiometry.py`, `tests/unit/test_stoichiometry.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Hand matrix for A+C→B+C matches expected net and incidence; permutation tests over 100 small networks; duplicate/unknown ID and fractional stoichiometry rejected; open-network column sum nonzero not erroneously conserved.

**Evidence status:** OPEN — implementation and observed qualification required.

#### C2 — Deterministic kinetics and mass balance

**Dependencies:** C1, B4.

**Implementation requirements:** Implement typed zero/first/second-order mass action and deterministic substrate-saturation rate, dimension checking and channel-by-channel independent oracle. Compute S·v, explicit rates and conserved relations; support reversible transfer via two channels. Prevent arbitrary code and silent truncation of higher-order laws.

**Deliverables:** `models/rates.py`, `solvers/scipy_adapter.py`, `examples/reversible-transfer.json`, `examples/enzyme-saturation.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Transfer analytic trajectory max error ≤1e-6, S·v oracle agrees for 100 random bounded networks, 2A channel consumption factor correct, catalytic rate uses catalyst concentration, Km positive guard, total conserved for transfer and enzyme model within 1e-7 scaled; open model not falsely flagged.

**Evidence status:** OPEN — implementation and observed qualification required.

#### C3 — Integer count stochastic simulation

**Dependencies:** C1, A5.

**Implementation requirements:** Implement bounded Gillespie direct method per M06 with binomial propensities, PCG64 named stream, exact integer state updates, absorbing state, event horizon and right-continuous samples. Reject concentration rate coefficients, impossible counts, unsupported time-varying schedules and nonlinear saturation. Report partial on event cap or underflow; no hidden clipping or integer rounding.

**Deliverables:** `solvers/ssa.py`, `schema/count_mode.py`, `tests/reference/test_ssa.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Exact count conservation over 100 seeded transfer trajectories; zero total propensity unchanged; 2A count factor correct at n=0,1,2,5; mocked deterministic uniforms exercise boundary selection and horizon equality; negative or overflowing counts rejected; no event after final time.

**Evidence status:** OPEN — implementation and observed qualification required.

#### C4 — Replicates, count expectation and ensemble analysis

**Dependencies:** C3, B1, A5.

**Implementation requirements:** Implement stable case/replicate seeds, sample means/SD/quantiles, common grid validation and explicit failed-run reporting. Compare first-order count death expectation to analytic binomial and separate ODE; no general concentration-to-count equivalence. Cap events and memory per plan; preserve raw per-replicate traces with IDs.

**Deliverables:** `analysis/ensemble.py`, `examples/stochastic-decay.json`, `examples/stochastic-transfer.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Fixed predeclared 4000 replicate pure-death fixture at N=20,p=.5, mean within 5 theoretical SE and variance within 20% of exact; same named streams under reordered execution; n=1 SD undefined; one failed replicate reported with correct denominators; quantile band labeled empirical.

**Evidence status:** OPEN — implementation and observed qualification required.

#### C5 — Reaction assurance and reference gallery

**Dependencies:** C2, C3, C4, B5.

**Implementation requirements:** Add independent exact integer left-null vectors, analytic reversible first-order trajectories, finite enumeration or Markov matrix comparison for a two-state count model, malformed rate adversaries. Compare exact count state updates and separate numerical conservation; document assumptions and units in all reaction examples. Run actual SDK/CLI result path.

**Deliverables:** `verification/C.json`, `tests/reference/test_reactions.py`, `examples/catalyst-incidence.json`, `examples/open-network.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** EX05–EX10 load, edit, run and export; integer invariants exact, numerical residuals within documented bounds, probability and event-timing tests pass; no unsupported deterministic-to-SSA conversion; test cap exhaustion and corruption; all C gates close before D5/F.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign D — Regulation, compartments and experiment analysis

#### D1 — Abstract Hill regulation and negative feedback

**Dependencies:** B1, B4, A3.

**Implementation requirements:** Implement stable activation/repression function, dimensionless abstract feedback and generated equations with strict K,n bounds; analytic residual for golden-ratio equilibrium. Signed influence graph metadata separate from reaction flow. No biological sequence or specific organism targeting.

**Deliverables:** `models/regulation.py`, `examples/negative-feedback.json`, `tests/reference/test_hill.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Activation at K=.5 fraction, at x=0 zero, monotonic property on 100 random cases; very large x/K stays finite; root (sqrt(5)−1)/2 for a=b=K=n=1 within 1e-7 residual; no invalid or organism-specific preset.

**Evidence status:** OPEN — implementation and observed qualification required.

#### D2 — Synchronous Boolean network

**Dependencies:** A2, A4, A5.

**Implementation requirements:** Implement bounded explicit truth tables with ordered inputs, simultaneous update, exact attractor/cycle detection and truncation status. Keep binary state and discrete ticks distinct from concentration or integer SSA counts. Stable node identity and event history, optional exact small state enumeration within budget.

**Deliverables:** `models/boolean.py`, `solvers/boolean.py`, `examples/boolean-clock.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Exhaustive all four states of 2-node clock agree with separately coded map; transient and period correct; permutation of node order preserves named dynamics; cap reached does not assert cycle; reject wrong table length and nonbinary input; synchronous counterexample distinguishes in-place update.

**Evidence status:** OPEN — implementation and observed qualification required.

#### D3 — Hypothetical SIR and SEIR teaching

**Dependencies:** B1, B4, A3.

**Implementation requirements:** Implement M08 aggregate closed models, typed nonnegative parameters and conservation, theoretical threshold only in valid idealized regime. UI metadata distinguishes sampled peak from analytic peak, count versus fraction, hypothetical assumptions and no clinical applicability. No real outbreak inputs or pathogen calibration; no intervention or harmful objective optimization.

**Deliverables:** `models/compartments.py`, `examples/closed-compartments.json`, `examples/latent-compartments.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Beta=0 analytic decay error ≤1e-6 scaled, total conservation ≤1e-7 scaled, I0=0 invariant, gamma=0 threshold undefined, sigma=0 edge case; invalid N=0 and mixed units rejected; teaching limitation included in all result metadata and exports.

**Evidence status:** OPEN — implementation and observed qualification required.

#### D4 — Parameter sweeps and experiment comparisons

**Dependencies:** B4, C4, D1, D2, D3.

**Implementation requirements:** Implement deterministic one/two-parameter finite grids with stable case IDs, explicit budgets, result fingerprints and side-by-side comparison at aligned time grids. Support discrete ticks and stochastic replicate plans without merging incompatible model modes. Include tolerance refinement experiment and immutable source revisions; reject ambiguous parameter paths.

**Deliverables:** `analysis/sweeps.py`, `schema/plan.py`, `examples/sweep-and-compare.json`, `examples/solver-tolerance.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** 3×4 sweep yields exactly 12 unique cases; case order stable; failed case listed not discarded; reference logistic K sweep agrees with closed form; same model revision plus changed tolerance distinct run fingerprint; incompatible units or grids fail comparison rather than silently interpolate.

**Evidence status:** OPEN — implementation and observed qualification required.

#### D5 — Integrated scientific verification of core families

**Dependencies:** B5, C5, D1, D2, D3, D4.

**Implementation requirements:** Exercise every core family via production SDK and CLI, compare independently authored analytic expectations, random invariants and metamorphic cases, test nonfinite results, zero states, degenerate equilibria, seed streams and domain limits. Verify excluded features are rejected rather than ignored. Record open scientific limitations and sources.

**Deliverables:** `verification/D.json`, `tests/reference/test_core_families.py`, `docs/scientific-contracts.md`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** All 16 example contracts pass on actual model engine; property suites ≥50 cases per applicable invariant, exact Boolean/SSA tests; failure injection yields nonzero CLI and terminal reason; no unqualified clinical/biological claims; D evidence ledger bound to source revision.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign E — Interactive workstation and scientific publishing

#### E1 — Interactive model editor and gallery

**Dependencies:** A5, D5.

**Implementation requirements:** Build loopback UI with project gallery, parameter forms, reaction and Boolean editing, network layout, equations and inspector. Use SDK validation, revision-aware saves, undo/redo and visible scope warnings. Actual operations create/edit/delete species/channels with referential integrity; no dummy controls or static outputs.

**Deliverables:** `studio/api.py`, `studio/static/editor.js`, `studio/static/gallery.js`, `tests/browser/test_editor.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Browser test creates EX05 copy, edits rate and adds valid channel, saves, runs and verifies changed numerical output, reloads same revision; invalid unit and dangling delete show field errors; stale tab conflict preserved; keyboard-accessible controls and no external network requests.

**Evidence status:** OPEN — implementation and observed qualification required.

#### E2 — Live jobs, trajectory and analysis panels

**Dependencies:** E1, D4, A5.

**Implementation requirements:** Implement bounded async jobs, cancel, progress and terminal result selection, linked charts and tables, rate matrix, phase plot, invariant diagnostics, discrete steps and empirical bands. State selection maps stable IDs across panels. Show stale results with revision labels and distinguish failure, partial and success. Do not report simulated progress based on timer.

**Deliverables:** `studio/static/jobs.js`, `studio/static/plots.js`, `studio/static/diagnostics.js`, `tests/browser/test_runs.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Browser tests start real jobs and poll states, cancel queued/running job, compare two runs, inspect actual array values, select node and highlight curve; failed job shows reason and is not included in successful compare; no synthetic progress; paginated arrays match SDK.

**Evidence status:** OPEN — implementation and observed qualification required.

#### E3 — Publication-quality stills and scientific exports

**Dependencies:** E2, A5.

**Implementation requirements:** Implement shared plot specification, Matplotlib SVG/Agg exports, CSV/NPZ/JSON with axis and unit metadata, multi-panel light/dark layouts, fixed scales and annotation. No visual smoothing without declaration, no fabricated points, invalid masks split segments, SVG escaping. Preserve actual plotted values and selected revision.

**Deliverables:** `render/plots.py`, `render/styles.py`, `interchange/csv.py`, `tests/integration/test_render.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Render every applicable EX family to SVG and PNG, parse SVG for units/title, compare plotted array and axis bounds with result, test 1280×720 and portrait readability, CSV/NPZ roundtrip exact IDs and numeric values; injection label escaped; images nonempty and generated from real runs.

**Evidence status:** OPEN — implementation and observed qualification required.

#### E4 — Animation timeline and MP4

**Dependencies:** E3, E2.

**Implementation requirements:** Implement integer-frame timeline, recorded-state mapping, optional declared continuous interpolation and discrete step hold; no invented SSA events. Camera and annotation tracks, frame manifest, CPU render and explicit FFmpeg/ffprobe capability. Publish frames even if video unavailable; no overwrite of completed films.

**Deliverables:** `render/timeline.py`, `render/video.py`, `tests/integration/test_video.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** 10-second 30fps fixture yields 300 numbered frames and verified 300-frame MP4 when qualified; duration within one frame; SSA count is never fractional; visual time mapping inspected first/middle/last; missing FFmpeg clear unsupported error and retained frames; cancellation leaves no COMPLETE film.

**Evidence status:** OPEN — implementation and observed qualification required.

#### E5 — Complete UX walkthrough and visual evidence

**Dependencies:** E1, E2, E3, E4, D5.

**Implementation requirements:** Run six end-to-end user journeys with saved examples, actual calculated outputs, scientific plots, animation and data exports. Add theme/keyboard/responsive checks, no external scripts, local API error states and readable scientific annotations. Produce actual screenshots and contact sheet from engine, clearly labeled with revision and input data. No mockup presented as product evidence.

**Deliverables:** `tests/browser/test_workflows.py`, `docs/gallery/`, `docs/user-guide.md`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Browser tests across core gallery including reaction edit, stochastic ensemble, Boolean attractor, compartment warning, sweep and export; screenshot capture 1280×720 plus narrow viewport; all plots nonoverlapping labels at target viewport; offline request audit; evidence manifest ties screenshots to model/run hashes.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign F — Initial release qualification

#### F1 — Native installation and packaging

**Dependencies:** A1, E5.

**Implementation requirements:** Create idempotent native venv installers, hash-locked deps and optional local wheelhouse, wrapper scripts and doctor. Bundle all static assets/examples in wheel, no editable-only imports. Document FFmpeg install separately and no sudo/admin needed for core Python. Do not modify global PATH or install optional backend silently.

**Deliverables:** `scripts/install.ps1`, `scripts/install.sh`, `scripts/aetherbio.*`, `wheel`, `docs/install.md`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Clean Windows and Ubuntu 3.11/3.12 matrix installs wheel and executes documented natural commands from arbitrary cwd; rerun installer preserves projects; network-denied installed core works; offline wheelhouse test per platform; missing optional FFmpeg doesn't block core.

**Evidence status:** OPEN — implementation and observed qualification required.

#### F2 — SDK, neutral exchange and evidence packet

**Dependencies:** A4, A5, E3, F1.

**Implementation requirements:** Finalize public SDK/CLI/API equivalence and versioned neutral bundles for AetherGrid, MathStudio, Scholar, Life and other planned engines. Include units, assumptions, arrays, hashes, diagnostic and model revision; strict relative artifact paths. Do not claim native integration without consuming-repo test. Add explicit lossy conversion reporting.

**Deliverables:** `interchange/neutral.py`, `docs/api.md`, `schemas/exchange-v1.json`, `tests/integration/test_exchange.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Roundtrip three neutral packets through independent reader, reject tampered hash and path traversal, installed CLI/SDK/API same numerical array and metadata for EX05; consume exported data with standalone Python fixture; documented version boundaries and native compatibility UNVERIFIED where inaccessible.

**Evidence status:** OPEN — implementation and observed qualification required.

#### F3 — Cross-platform scientific and adversarial CI

**Dependencies:** D5, E5, F1, F2.

**Implementation requirements:** Establish native OS/Python matrix, independent scientific reference suite, Hypothesis, lint/type checks, browser and wheel smoke, explicit video lane with real binaries. Falsify stale state, malformed archives, injection, cancellation, memory budget and solver status claims. Scoped CI for development, integrated matrix for release. No skip of core gate or allow-failure masking.

**Deliverables:** `.github/workflows/ci.yml`, `tests/adversarial/`, `verification/gates.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** All required jobs genuinely green on same revision; report skipped optional tests separately; 20 named adversarial cases and relevant core property suites pass; coverage of all R01–R12 applicable core surfaces; failure record and rerun after fix; no CI claim before observed logs.

**Evidence status:** OPEN — implementation and observed qualification required.

#### F4 — Performance, provenance and license qualification

**Dependencies:** F1, F2, F3.

**Implementation requirements:** Implement pinned workload generator, raw timing/memory capture and correctness-before-speed gate; record CPU, OS, Python/BLAS, threads, versions, seeds, sample counts and output bytes. Produce dependency SBOM and upstream model/data licenses. Distinguish compute, compile, serialization, render and end-to-end.

**Deliverables:** `benchmarks/plans/core.json`, `benchmarks/run.py`, `THIRD_PARTY_NOTICES.md`, `verification/performance.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Run five warm trials per workload and one cold, disclose median/range/p95 method and peak RSS; no fabricated numbers or unmeasured speed claims; compare equivalent semantics; report targets missed with explicit disposition; all installed deps reviewed and bundled assets licensed.

**Evidence status:** OPEN — implementation and observed qualification required.

#### F5 — Initial release closure and handoff

**Dependencies:** B5, C5, D5, E5, F1, F2, F3, F4.

**Implementation requirements:** Reconcile actual revision, closed requirements, evidence IDs, failed attempts, known limitations, dependency versions and native compatibility. Verify every A–F gate and complete user workflows on installed artifacts; package source/wheel/checksums and user guide, include G–L next actions. No automatic merge/tag/publish without authority; no certification based on README badges.

**Deliverables:** `verification/release-AF.json`, `README.md`, `docs/expansion.md`, `release artifact manifest`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** All 30 A–F IDs reachable from F5 and verified or explicit user-accepted deviation; core scientific gates cannot be waived for schedule; native matrix and clean install evidence current; release status qualified only with all hard gates; otherwise partial with exact blockers.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign G — SBML and COMBINE interoperability

#### G1 — Standards capability and secure parsing

**Dependencies:** F5.

**Implementation requirements:** Inspect pinned libSBML and specification, supported Level 3 Core subset, validate before import, disable external entity/network access, bound XML bytes/depth/node count and parse in isolated worker. Inventory unsupported features including packages, rules, events, variable volume, delays and user functions; preserve original bytes and diagnostic list. No silent partial model import.

**Deliverables:** `interchange/sbml.py`, `schemas/sbml-capabilities.json`, `tests/adversarial/test_xml.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Valid synthetic L3V2 fixture recognized; malformed XML, external entity, oversized and unsupported feature fixtures rejected with precise reason and no outbound access; libSBML availability probed on both OSes; missing optional library leaves core usable.

**Evidence status:** OPEN — implementation and observed qualification required.

#### G2 — Bounded SBML import and semantic translation

**Dependencies:** G1, C2, A3.

**Implementation requirements:** Map only verified constant-volume, well-mixed synthetic deterministic mass-action channels and constant parameters to native model. Respect `hasOnlySubstanceUnits`, initial amount vs concentration, compartment size, species boundary/constant flags, unit definitions and kinetic-law basis; reject any unsupported flag instead of approximating. Verify math AST belongs to permitted rate subset. Record mapping and raw source hash.

**Deliverables:** `interchange/sbml_mapping.py`, `tests/reference/test_sbml_mapping.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Synthetic reversible transfer in amount and concentration forms with nonunit volumes produce identical canonical concentration curves after proper conversion; boundary species and ambiguous units rejected; 20 invalid/unsupported AST and dimensional cases; original SBML remains immutable.

**Evidence status:** OPEN — implementation and observed qualification required.

#### G3 — SBML export and differential validation

**Dependencies:** G2.

**Implementation requirements:** Export only native models in the supported subset as valid SBML L3 Core, declare units and species semantics, use standard library builder, preserve identifiers and reversible directed channel meaning. Run libSBML consistency checks and compare analytic results and independently installed RoadRunner/COPASI where qualified. Record backend/standards version; no all-SBML claim.

**Deliverables:** `interchange/sbml_export.py`, `tests/integration/test_sbml_roundtrip.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Three synthetic model roundtrips preserve state order mapping, amount/concentration and rates, trajectory within 1e-6 scaled; external engine differential result on same time grid recorded if installed; unsupported export rejected; if independent backend unavailable its gate remains UNVERIFIED, not passed by libSBML parsing alone.

**Evidence status:** OPEN — implementation and observed qualification required.

#### G4 — SED-ML and COMBINE archive experiment subset

**Dependencies:** G2, G3, D4.

**Implementation requirements:** Implement bounded local OMEX reader/writer with manifest, one supported SBML model and uniform time-course task, explicit output columns and solver algorithm identifier mapping. Repeated tasks, changes, arbitrary KiSAO aliases and remote references rejected until supported. Safe extraction no symlinks, traversal, duplicate normalized paths or zip bomb; preserve original archive.

**Deliverables:** `interchange/combine.py`, `schemas/experiment-exchange.json`, `tests/adversarial/test_omex.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** One archive runs synthetic transfer and matches direct model trajectory; exported archive reimports with same experiment grid and declared algorithm; 15 malicious archive cases rejected; unsupported repeated task and unknown algorithm give explicit errors; validate using independent standards tool when available.

**Evidence status:** OPEN — implementation and observed qualification required.

#### G5 — Standards qualification and compatibility ledger

**Dependencies:** G1, G2, G3, G4, F3.

**Implementation requirements:** Build supported-feature matrix with exact standard versions, license review, platform availability and fail-closed behavior; execute official test-suite cases only within supported and benign subset, document excluded constructs rather than treating as failures or passes. Keep curated synthetic archive and reference model fixtures.

**Deliverables:** `verification/G.json`, `docs/standards.md`, `examples/standards/`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Every advertised import/export feature has positive and negative tests; ≥10 distinct supported/unsupported cases documented, all claimed supported fixtures pass; native optional wheels on Windows/Ubuntu verified or platform limitation declared; external comparator evidence scoped, no full standards compliance claim.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign H — Advanced mathematical and stochastic analysis

#### H1 — Exact structural invariants and sparse representation

**Dependencies:** F5, C5.

**Implementation requirements:** Add rational elimination for small bounded integer S and numerical sparse representation for larger systems, compute rank and invariant basis with separate exact versus approximate labels. Normalize integer basis deterministically, keep disconnected species and reaction cycles, enforce rational numerator/denominator bit budget. Distinguish conservation relation from physically meaningful nonnegative conservation law.

**Deliverables:** `analysis/structural.py`, `core/sparse_stoichiometry.py`, `tests/reference/test_nullspace.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Enumerate 100 small integer matrices and check each exact basis vector l^T S=0 and dimension m−rank; compare rank against independent minors on small cases; ill-conditioned float rank differs only under stated tolerance; rational budget fails explicit; sparse and dense derivatives agree.

**Evidence status:** OPEN — implementation and observed qualification required.

#### H2 — Stiffness and Jacobian diagnostics

**Dependencies:** H1, B4.

**Implementation requirements:** Implement analytic Jacobians for typed mass-action and supported Hill families, sparse Jacobian pattern and numerical cross-check, method comparison and stiffness indicators clearly heuristic. Preserve declared tolerances and solver effort; compare RK45, BDF and Radau on benign multiscale decay. Detect invalid state domain and use one-sided finite differences when needed.

**Deliverables:** `solvers/jacobians.py`, `analysis/stiffness.py`, `tests/reference/test_stiff.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Analytic derivative versus separately evaluated finite difference on 100 interior states within 1e-5 scaled; stiff two-rate decay agrees with closed form within 1e-6 scaled for implicit methods; no automatic method superiority claim; evaluation count and failure reason recorded; sparse/dense Jacobian shape correct.

**Evidence status:** OPEN — implementation and observed qualification required.

#### H3 — Bounded steady-state and bifurcation demonstrations

**Dependencies:** H1, H2.

**Implementation requirements:** Add bounded small root/least-squares equilibrium candidate search for declared benign abstract model families, deduplicate using explicit distance tolerance, verify original residual and admissibility. Parameter continuation records branches and failed steps; no completeness or global stability claim. Show marginal eigenvalues and conserved manifold issues; synthetic scalar bifurcation teaching examples only.

**Deliverables:** `analysis/steady_state.py`, `analysis/continuation.py`, `examples/advanced/`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Analytic logistic and feedback roots recovered within 1e-6; rejected inadmissible negative root and high-residual solver success; singular continuum flagged; parameter branch known scalar fixture reproduced within 1e-5; no declaration that sampled branches enumerate all equilibria.

**Evidence status:** OPEN — implementation and observed qualification required.

#### H4 — Piecewise schedules and exact observation semantics

**Dependencies:** H2, D4, A5.

**Implementation requirements:** Support declared exogenous parameter schedules at increasing finite times for benign generic transfer/population experiments, split deterministic integration at boundaries, carry state continuously and record right-continuous parameter choice. Do not silently use arbitrary event rules or extend to stochastic schedules. Record schedule hash and distinguish output samples from steps.

**Deliverables:** `schema/schedules.py`, `solvers/piecewise.py`, `tests/reference/test_schedule.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Two-stage linear decay matches piecewise analytic product within 1e-6; time exactly at boundary uses new parameter while state continuous; duplicate or unordered times rejected; same schedule under time conversion produces matching result; stochastic schedule refused; no missed interval or double step.

**Evidence status:** OPEN — implementation and observed qualification required.

#### H5 — Stochastic research and independent simulator comparison

**Dependencies:** H1, H4, C5.

**Implementation requirements:** Add optional separately installed GillesPy2 or independently qualified generic count simulator for benign synthetic networks, preserve convention mapping and record GPL implications. Compare distributions and exact conservation, not random trajectories. Include finite Markov chain transition oracle for bounded count cases, independent named streams, convergence of empirical means. No tau-leap acceleration until separately justified.

**Deliverables:** `interchange/stochastic_backend.py`, `verification/H.json`, `tests/reference/test_stochastic_research.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Pure death and two-state transfer distributions pass fixed predeclared moment criteria with sample size disclosed; finite generator row sums zero, probability mass and nonnegativity checked; unsupported rates rejected; optional dependency failure explicit; H1–H5 evidence reviewed and no broader stochastic compatibility claimed.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign I — Constraint-based metabolism (synthetic models)

#### I1 — Constraint-based model schema and linear algebra

**Dependencies:** F5, H1.

**Implementation requirements:** Create separate synthetic steady-state flux model family with stoichiometry, flux IDs, units, finite or explicit infinite bounds and linear objective. Distinguish signed reversible flux from nonnegative reaction-channel propensity, forbid accidental interpretation as kinetics. Reject inconsistent bounds and nonfinite coefficients. Preserve generic mathematical model context, no organism design workflow.

**Deliverables:** `schema/flux.py`, `models/flux.py`, `tests/unit/test_flux.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Schema accepts hand-specified three-flux flow fixture, rejects swapped bounds and inconsistent units; row/column order stable under permutation; zero S rows reported; no kinetic simulation command available for flux model; neutral export contains correct flux units.

**Evidence status:** OPEN — implementation and observed qualification required.

#### I2 — LP backend and primal certificate diagnostics

**Dependencies:** I1, A4.

**Implementation requirements:** Use SciPy HiGHS linear programming for maximize objective via explicit minimization sign change; record solver status, candidate feasibility and objective independently, evaluate original S·v, bounds and finite results. Distinguish infeasible, unbounded, feasible but not certified and solver optimum within tolerances. No biological optimization claims beyond synthetic flow allocation.

**Deliverables:** `solvers/flux_lp.py`, `analysis/flux_diagnostics.py`, `tests/reference/test_flux_lp.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Synthetic cap-10 two-sink flow optimum 10, residual ≤1e-8, bound violation ≤1e-8; infeasible and unbounded hand fixtures correctly labeled; perturb returned v to violate balance and detect; objective sign checked independently; never present infeasible vector as valid solution.

**Evidence status:** OPEN — implementation and observed qualification required.

#### I3 — Flux variability and alternative optima

**Dependencies:** I2.

**Implementation requirements:** For selected generic flux coordinates, minimize and maximize under original constraints and objective retention tolerance fixed before execution; report interval, solve statuses and objective tolerance. No assumption one solver vertex is uniquely predicted. Cap number of requested solves, preserve distinct case IDs and residual diagnostics.

**Deliverables:** `analysis/flux_variability.py`, `examples/advanced/alternative-flows.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Two sinks each span [0,10] to 1e-7 at optimum total 10; unique simple path has singleton interval; infeasible objective restriction produces failure, not zero ranges; 100 small bounded polytope comparisons against enumerated vertices; interval ordering and conservation verified.

**Evidence status:** OPEN — implementation and observed qualification required.

#### I4 — Optional COBRApy/FBC interoperability

**Dependencies:** I1, I2, G1.

**Implementation requirements:** Inspect COBRApy solver and licensing, support only a bounded, explicitly synthetic FBC import/export subset with known flux units and objective direction, reject gene-protein rules, organism-specific engineering data and unsupported packages. Never download models automatically. Keep raw source provenance and semantic mapping. Optional dependencies absent from core imports.

**Deliverables:** `interchange/fbc.py`, `tests/integration/test_fbc.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Synthetic FBC fixture roundtrips, objective and bounds identical, native and optional solver objectives agree within 1e-7 with original primal residuals; malformed mapping and unsupported features rejected; actual cross-platform probe and license check recorded or unverified.

**Evidence status:** OPEN — implementation and observed qualification required.

#### I5 — Flux laboratory and scientific review

**Dependencies:** I2, I3, I4, E3.

**Implementation requirements:** Build separate generic flow editor/view with S matrix, signed flux arrows, objective and alternative-optima intervals, candidate diagnostics and status. Arrow width derived from computed flux magnitude with legend, reverse orientation explicit. Distinguish optimization constraints from kinetic reaction rates and real biological phenotypes; maintain benign synthetic scope.

**Deliverables:** `studio/static/flux.js`, `render/flux.py`, `verification/I.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Browser edits synthetic bound and objective, runs actual LP, verifies changed objective, shows alternative solution intervals and residual; export SVG/CSV with signed units; missing optional FBC adapter visible; I1–I5 gates and no misleading real-material/organism inference.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign J — Benign model calibration and uncertainty

#### J1 — Typed observations and experimental data lineage

**Dependencies:** F5, D4.

**Implementation requirements:** Import bounded synthetic or benign non-sensitive time-series CSV with state IDs, explicit units, time basis, uncertainty if known, missing mask and optional replicate ID. Preserve raw bytes and data hash; disallow inferred zeros, duplicate ambiguity and silent interpolation. Explicit train/holdout split frozen before fitting.

**Deliverables:** `schema/observations.py`, `interchange/observations.py`, `tests/unit/test_observations.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** 20 valid/invalid observation fixtures; time/units converted equivalently, missing mask preserved, duplicate time requires replicate identity, split no overlap and deterministic; invalid uncertainty ≤0 rejected; export and reimport preserves source IDs and units.

**Evidence status:** OPEN — implementation and observed qualification required.

#### J2 — Bounded parameter estimation for benign models

**Dependencies:** J1, H2.

**Implementation requirements:** Implement least_squares for bounded synthetic logistic growth and first-order transfer, explicit parameter IDs, initial guesses, bounds, residual definition and solver failure. Use actual deterministic model evaluation on observations; maintain objective evaluation budget and numerical tolerances; no fitting of pathogen transmission or organism engineering traits. Distinguish fit from mechanistic validation.

**Deliverables:** `analysis/fitting.py`, `tests/reference/test_fit.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Noise-free synthetic transfer parameter recovered within 1e-5 when identifiable; logistic fixture fit converges from declared start within 1e-4; infeasible bounds and solver failure explicit; weighted residual verified by hand; holdout not used in objective; fit metadata records source model/data hashes.

**Evidence status:** OPEN — implementation and observed qualification required.

#### J3 — Identifiability, sensitivities and residual analysis

**Dependencies:** J2, H2.

**Implementation requirements:** Compute finite-difference local sensitivity matrix with scale and step, SVD rank/condition diagnostics, residual plots and profiles for benign fitted families. Report correlation of parameter effects and ambiguity, not automatic structural identifiability proof. Include redundant decay parameter sum counterexample and profile over bounded grid.

**Deliverables:** `analysis/identifiability.py`, `analysis/sensitivity.py`, `tests/reference/test_identifiability.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Independent analytic derivative for linear decay agrees within 1e-5 scaled; redundant two-parameter example yields rank one and flat profile direction, not false unique fit; step refinement checked; degenerate zero observation sensitivity handled; rank threshold and scales included in evidence.

**Evidence status:** OPEN — implementation and observed qualification required.

#### J4 — Uncertainty propagation and held-out comparisons

**Dependencies:** J1, J2, J3, C4.

**Implementation requirements:** Implement explicit parameter draws for benign mathematical models, bounded seeded ensemble, conditional empirical intervals and optional residual bootstrap only with stated assumptions. Compare fitted trajectories on held-out observations using explicit error metrics and units. Preserve failed replicates and record selection criteria; no clinical confidence or forecast claim.

**Deliverables:** `analysis/uncertainty.py`, `tests/reference/test_uncertainty.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Fixed synthetic distribution sample mean/variance agree with analytic within preset bounds, deterministic named streams under reordering, n=1 intervals marked limited, holdout RMSE checked by hand, failure counts retained; label empirical uncertainty and residual bootstrap assumptions separately.

**Evidence status:** OPEN — implementation and observed qualification required.

#### J5 — Calibration workstation and evidence closure

**Dependencies:** J1, J2, J3, J4, E5.

**Implementation requirements:** Add editable benign synthetic observations, explicit fit parameters/bounds, train/holdout view, residual and sensitivity plots, diagnostic badges and evidence packet. Provide example showing identical fit from nonidentifiable parameter pairs and explanatory limitations. Keep raw data and fitted outputs in separate revisions.

**Deliverables:** `studio/static/fitting.js`, `render/fit.py`, `verification/J.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Browser imports synthetic data, fits transfer, inspects holdout/residual, edits bounds, sees diagnostic changes and exports actual fit report; rank-deficiency warning shown; no data leakage or hidden calibration; all J gates supported by numerical tests and actual browser artifacts.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign K — Ecosystem interoperability and reproducible research

#### K1 — AetherLife aggregate experiment bridge

**Dependencies:** F2, F5.

**Implementation requirements:** Inspect actual AetherLife formats at implementation, import only completed aggregate observations with seed/tick metadata, model ID and explicit mapping from ticks to time if supplied. No rerun or state reconstruction from aggregate metrics. Compare a synthetic well-mixed model to imported aggregate trace without equating spatial agents to ODE state; retain producer provenance.

**Deliverables:** `interchange/life.py`, `schemas/life-observation-v1.json`, `tests/integration/test_life.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Neutral aggregate fixture roundtrips and mismatched units/tick mapping rejected; actual pinned AetherLife sample consumed with read-only adapter where accessible; plot distinguishes measured-in-simulation aggregate and analytical model; if native format unavailable, neutral path passes and native integration remains UNVERIFIED.

**Evidence status:** OPEN — implementation and observed qualification required.

#### K2 — AetherGrid and Statistics integration

**Dependencies:** F2, J1, J4.

**Implementation requirements:** Export long typed observation/run/ensemble tables and summary diagnostics with units, valid masks and row keys; accept explicitly mapped benign tabular input. Inspect real Grid/Statistics SDK before native adapter; no spreadsheet or generic inference rewrite. Preserve failed run counts and uncertainty type. No formula execution in imported CSV.

**Deliverables:** `interchange/grid.py`, `interchange/statistics.py`, `tests/integration/test_tables.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Roundtrip three neutral tables preserving null vs zero, IDs, numeric values and units; injection-safe spreadsheet export mode explicitly documented; actual native consumer smoke where accessible or marked unverified; compare independent summary calculations to exported values.

**Evidence status:** OPEN — implementation and observed qualification required.

#### K3 — MathStudio, Graph and visual authoring adapters

**Dependencies:** F2, E4, H3.

**Implementation requirements:** Export trajectories, phase-line samples, signed typed network topology, layout metadata, stills/video and presentation time mapping. Avoid pretending Graph edges imply biological causal inference or reaction semantics; Graph owns generic analysis, Bio owns kinetics. Inspect consumer schema before native adaptation; use independent versioned neutral packet otherwise.

**Deliverables:** `interchange/mathstudio.py`, `interchange/graph.py`, `interchange/media.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Graph packet preserves species/channel bipartite identity including catalysts; time-series and phase data exactly match run bundle; 30-frame asset manifest timestamps and hashes validate; actual native consumer test where accessible, unsupported fields reported rather than silently dropped.

**Evidence status:** OPEN — implementation and observed qualification required.

#### K4 — Scholar, Molecule, Numerics and Optimization contracts

**Dependencies:** F2, J5, I5.

**Implementation requirements:** Supply Scholar evidence bundles with assumptions and claim boundaries; optional molecular identity references only, no molecular calculation or sequence generation. Define reusable typed ODE/LP request and result contracts with solver capability, units and residuals for proposed Numerics/Optimization engines. Inspect actual packages before delegating, never substitute missing solver silently.

**Deliverables:** `interchange/scholar.py`, `interchange/molecule.py`, `interchange/solver_protocol.py`, `docs/integrations.md`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Evidence packet independently parsed with source hashes and diagnostics; molecular ID mapping does not change model concentrations; neutral solver request roundtrip; actual supported SDK adapter tested against reference result when available, otherwise unverified native route; no neighbor repo modifications.

**Evidence status:** OPEN — implementation and observed qualification required.

#### K5 — Reproducible research notebook and interoperability closure

**Dependencies:** K1, K2, K3, K4, G5, J5.

**Implementation requirements:** Provide local project collections with ordered model/run references, notes, assumptions, comparisons, figure exports and immutable evidence manifests. No code-executing notebooks by default, no AI-generated claims. Validate cross-project adapters against pinned consumer versions, replay chosen model and show differing numeric tolerance rather than hiding version drift.

**Deliverables:** `studio/static/research.js`, `verification/K.json`, `docs/research-workflows.md`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** One benign end-to-end study from input model to fit/sweep, rendered figure and neutral Scholar/Grid packet replays on clean workspace; tampered artifact rejected; source revision changes mark comparison stale; native adapter matrix explicitly qualified/unverified; K gates documented and no automatic publication.

**Evidence status:** OPEN — implementation and observed qualification required.


### Campaign L — Scalability and advanced research qualification

#### L1 — Sparse performance and bounded large models

**Dependencies:** H1, H2, I5.

**Implementation requirements:** Add sparse reaction matrix and Jacobian paths with explicit size and density thresholds selected via profiling, preserve state/reaction IDs and floating behavior. Enforce memory estimates and time/event budgets; no unbounded dense materialization. Qualify generic synthetic sparse model cases; no genome-scale or organism-specific prediction claims.

**Deliverables:** `core/sparse_stoichiometry.py`, `benchmarks/plans/scale.json`, `tests/reference/test_sparse.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Dense/sparse derivative and trajectory match within declared tolerance on 20 generated models; sparse path handles 1000 states/2000 channels within documented target on reference host or reports missed target; peak RSS and timing raw evidence; reject over-budget matrix before allocation.

**Evidence status:** OPEN — implementation and observed qualification required.

#### L2 — Parallel replicates, checkpoints and replay

**Dependencies:** C4, D4, L1, A5.

**Implementation requirements:** Add bounded CPU worker pool with spawn, stable named streams independent of task order and cancellation, atomic per-case result commits and resumable sweep/replicate plan. Resume completed independent cases only when inputs/lock/hash match; no guessed continuation of adaptive ODE or SSA unless complete state qualified. Limit BLAS threads to avoid oversubscription.

**Deliverables:** `jobs/parallel.py`, `jobs/checkpoints.py`, `tests/adversarial/test_replay.py`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Sequential vs parallel case IDs and integer trajectories identical within same lock/seed, float arrays meet tolerance; kill/restart mid-plan resumes only incomplete cases, mismatch invalidates checkpoint, cancellation no late publication; report worker count and measured RSS.

**Evidence status:** OPEN — implementation and observed qualification required.

#### L3 — Optional acceleration and external solver qualification

**Dependencies:** L1, L2, H5.

**Implementation requirements:** Profile CPU bottlenecks before optional Numba/CuPy or external engine route; only admit accelerator for a bounded benign kernel with identical mathematical semantics and error budget. GPU never required, no fallback masquerading as accelerated run. Record device, precision, transfer cost and version. If no justified benefit, retain CPU route and document N/A rationale.

**Deliverables:** `solvers/backends.py`, `.github/workflows/optional-backends.yml`, `verification/backends.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Each advertised backend passes same original-model reference and adversarial tests, end-to-end timings include transfer, CPU fallback on missing GPU verified, backend ID correct; no performance claim without measured comparable runs; unsupported optional backend not core failure.

**Evidence status:** OPEN — implementation and observed qualification required.

#### L4 — Advanced installation, documentation and research benchmarks

**Dependencies:** G5, H5, I5, J5, K5, L2, L3.

**Implementation requirements:** Build extras with platform-specific constraints, clean installers and optional doctor probes; update full scientific limitations and license notices, pin external models/fixtures. Benchmark sparse ODE, stochastic ensemble, flux LP, rendering and adapter overhead using equivalent semantics, separate cold and warm runs. No mandatory external dependencies.

**Deliverables:** `requirements/optional/`, `benchmarks/run_advanced.py`, `docs/advanced.md`, `verification/advanced-perf.json`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** Native Windows/Ubuntu core and advertised extras clean tests, missing optional path passes core smoke, raw five-trial workload reports and reproducibility manifest; license inventory and data provenance complete; advanced docs include unsupported standards and backend limits; missed targets explicitly reported.

**Evidence status:** OPEN — implementation and observed qualification required.

#### L5 — Integrated research release and independent assurance

**Dependencies:** F5, G5, H5, I5, J5, K5, L1, L2, L3, L4.

**Implementation requirements:** Reconcile every A–L requirement, branch ancestry, evidence IDs, failed attempts, exclusions, scientific validity and optional capability matrix. Re-run independent reference fixtures through production routes and complete native CI on current revision. Preserve unresolved failures, distinguish core release from advanced optional qualification. Provide next-action ledger, no automatic merge/release.

**Deliverables:** `verification/release-AL.json`, `README.md`, `release manifest`, `future-development.md`; scoped test evidence and requirement ledger update.

**Measurable acceptance:** All 60 IDs reachable from L5, every hard gate verified or explicit owner-accepted deviation consistent with scientific scope; full native CI and wheel artifacts actual; optional unavailable gates not claimed; no fabricated benchmark, biological validation or standards compliance; final disposition qualified only for supported verified scope.

**Evidence status:** OPEN — implementation and observed qualification required.

## 8. Qualification, performance and operational runbook

### 8.1 Verification structure and scientific independence

Use a requirement-to-evidence register, not a single Boolean `tests passed`. Every entry records requirement ID, subcampaign, exact commit and parent, environment and lock digest, command, input/model hash, expected value or invariant and its origin, observed output with tolerances, gate disposition, log/artifact path and independent oracle lineage. `VERIFIED` requires observed relevant evidence. A failed gate preserves the original failing input and first violated invariant. Repair the earliest invalidated layer, then rerun all affected dependent gates; do not rerun an unchanged failing command indefinitely. If same-cause repair repeats three times without new evidence, mark blocked and report. Never replace a failed gate with an easier test. If multiple tests share NumPy/SciPy implementation ancestry, count them as corroboration, not independent engines. Mathematical formula, independent enumeration and separate expected-value calculation are independent *methods*, not automatically independent model agents. Do not assert a proof of arbitrary numerical correctness from finite fixtures.

Required test organization: pure schema/unit tests; analytic/reference tests; property tests on finite bounded valid and invalid domains; adversarial tests; integration via installed SDK/CLI and loopback API; browser workflows on actual results; renderer semantic checks; packaging clean install; real MP4 export in explicit lane; separate optional backends. Reference fixtures keep independent expected values outside production modules. No mock solver in qualification except deliberately injected failure tests. Unit test mocks for job lifecycle are permissible when integrated real job tests exist. Predeclare stochastic thresholds and sample counts, do not repeatedly change seed until successful. Use a fixed test seed for reproducibility plus optional stress seed list; report uncertainty of moment estimates and no universal guarantee. Include Hypothesis shrinking and preserve minimized regression case. For stochastic count invariants use exact integer equality, never loose float tolerances. Deterministic conservation uses scale-aware absolute/relative thresholds; for tiny positive concentrations compare against analytic concentration with absolute tolerance rather than unconditioned log residual. Require refinement and diagnostics when scientific claim relies on resolving small concentrations; no claim of relative accuracy near underflow.

Adversarial register (mandatory core counterexamples):

| ID | Attack | Required observation |
|---|---|---|
| Q01 | Count state 2.5 or bool-as-int | Reject, no rounding |
| Q02 | Source-only reaction with nonzero column sum | No invented total conservation |
| Q03 | Catalyst appears on both sides | Net zero for catalyst, rate still depends on it |
| Q04 | ODE rate given to SSA | Reject incompatible convention |
| Q05 | Second-order identical reactants n=1 | Zero propensity, no negative state |
| Q06 | Zero propensity and event budget exhaustion | Distinct absorbing vs failed states |
| Q07 | Next event beyond end or exactly at observation | No late transition, right-continuous event handling |
| Q08 | Negative state or nonfinite derivative | Fail or explicitly warn within bounded tolerance; no clipping |
| Q09 | r=0 and N0=0 logistic | Correct equilibrium/trajectory, no hidden positive seed |
| Q10 | Singular competition coexistence | Nonunique/undetermined, no arbitrary root |
| Q11 | Imaginary Jacobian eigenvalues | No false stable-attractor classification |
| Q12 | SIR gamma=0, total N=0 | Undefined threshold or invalid total; no divide-by-zero result |
| Q13 | Boolean in-place vs synchronous map | Correct simultaneous update |
| Q14 | Named RNG streams reordered | Same case stream within pinned environment |
| Q15 | One successful and one failed replicate | Correct denominator and explicit failure count |
| Q16 | Model revision changed while run active | Old run remains linked to frozen input |
| Q17 | Stale tab save and cancellation race | Conflict/no late success; no overwritten revision |
| Q18 | NaN, huge archive, path traversal, XML external entity | Explicit rejection and no unauthorized file/network access |
| Q19 | Missing optional library or ffmpeg | Core remains usable; unsupported operation reported |
| Q20 | User-controlled plot label with markup | Escaped safe text, no script execution |
| Q21 | SSA interpolation or invalid sample | No fractional count or fabricated event |
| Q22 | Incomplete solver time grid | Partial/failed, not successful final trajectory |
| Q23 | FBA alternative optima and infeasible candidate | Objective interval and residual diagnostics, no uniqueness claim |
| Q24 | Redundant parameter sensitivities | Rank deficiency visible, no guaranteed unique estimate |
| Q25 | Model described as empirical or clinical without data | Provenance and scope warning, no unsupported claim |

Before F5 perform a separate evidence review against original hard requirements rather than simply rerunning tests written by the implementing component. Distinguish application correctness from validity of a biological model and from empirical evidence. No general clinical or biological efficacy validation is in scope. F3 and L5 require native Windows and Ubuntu observed CI artifacts. A core release can be qualified only for A–F supported features. Missing optional advanced backend is not core failure but must remain unqualified in advanced matrix. A milestone marker or green scoped job is not full release. F5 and L5 may not self-certify performance superiority or SOTA.

### 8.2 Benchmark plans and targets (not measurements)

Reference budget assumption: ordinary four-core x86-64 CPU, 8 GB RAM, no GPU, one BLAS thread for single-run benchmarks. Actual machine characteristics must be recorded before comparison. Targets are engineering budgets, not factual claims about achieved speed. Measure peak resident memory of process and child where possible, record method and platform limitations. Warm runs after one explicit warm-up, at least five independent timing observations per workload, median, min/max and quantile method; for five trials do not overinterpret p95. For stable tail estimates use ≥30 observations where practical. Include cold import and startup separately. Report algorithmic complexity: dense S v O(mn), sparse O(nnz); per-event direct-method scanning O(n) plus propensity recomputation, state memory O(m), output O(samples*m) or event count; adaptive ODE cost depends on RHS/Jacobian evaluations and stiffness, not merely output samples. Dense Jacobian factorization can dominate with dimension; sparse performance must be measured, not assumed.

| Workload | Fixed definition | Target budget |
|---|---|---|
| P01 | 2-state reversible ODE, 1001 output times, rtol 1e-8 | <0.25 s warm compute; <64 MB incremental RSS |
| P02 | 100-state synthetic sparse network, 200 channels, 1001 outputs | <3 s compute; <256 MB incremental RSS |
| P03 | 1000 independent pure-death runs, N=20, 101 samples | <8 s end-to-end compute excluding static render; <256 MB incremental RSS |
| P04 | 20 logistic sweep cases, 1001 samples each | <4 s warm; no dropped cases |
| P05 | Network canvas 256 states/512 channels, layout frozen | <150 ms selection response p95 over 30 actions, measured browser timing |
| P06 | 1920×1080 static two-panel plot | <2 s warm render, axis and data parity |
| P07 | 300 frames, 720p draft movie, fixed simple plot | <180 s end-to-end CPU including encoding; verify frame count |
| P08 | Advanced 1000-state/2000-channel sparse model | <30 s for declared nonstiff fixture; <1 GB incremental RSS; no hidden dense expansion |

Budgets are provisional and must be measured on actual hardware. If missed, diagnose and report; never weaken accuracy to meet speed. Compare baseline and optimized variants on identical equations, initial conditions, solver tolerances, time grid, event budgets, output schema, thread count and validation. No comparison of stochastic approximations to exact simulation without accuracy and distribution checks. Include serialization and rendering overhead separately and end-to-end if claiming faster user workflow. GPU trials only if hardware available and justified; include data transfers and initialization. Do not claim hardware capability from installed package name. Benchmark report machine-readable JSON and raw logs; scripts deterministic input generators, no proprietary dataset required.

### 8.3 Installation and operational requirements

Proposed native scripts (implement exact command behavior, not these prose examples alone): root `scripts/install.ps1` resolves repository root with `$PSScriptRoot`, selects supported Python (`py -3.12` or explicit `-PythonPath`), checks existing `.venv` interpreter, creates environment only when absent, invokes its `python -m pip` with pinned requirements and wheel, propagates exit status. `scripts/install.sh` resolves path robustly, uses `set -eu`, supports `PYTHON` variable, verifies venv and uses `.venv/bin/python`, never modifies global environment. `--wheelhouse` or corresponding PowerShell switch uses `--no-index --find-links` and pinned requirements. Document native Python installation prerequisite. Separate development extras from installed user wheel. Do not silently use user/global Python when venv creation fails. Existing incompatible venv is diagnosed and requires explicit recreation, preserving workspaces. Scripts do not run `sudo`, download models at runtime or force network access. Wrapper passes arguments literally and returns exit code. For portability use `pathlib`, UTF-8, atomic same-volume replace, no POSIX-only signal handling in core; test paths with spaces and Unicode. Port 8772 default chosen to reduce collision with existing Aether servers; allow override. Localhost only and no opening browser if `--no-open` requested. Stop via Ctrl+C and clean worker shutdown. `doctor` checks version, writable workspace, core imports and optional FFmpeg/ffprobe, no network probe unless explicitly requested.

```
# Windows PowerShell, from checkout
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
.\scripts\aetherbio.ps1 doctor
.\scripts\aetherbio.ps1 new lab --template logistic-growth
.\scripts\aetherbio.ps1 serve --workspace lab --port 8772

# Ubuntu, from checkout (supported Python and python3-venv already installed)
bash scripts/install.sh
bash scripts/aetherbio.sh doctor
bash scripts/aetherbio.sh new lab --template logistic-growth
bash scripts/aetherbio.sh serve --workspace lab --port 8772
```

Expected output: local studio URL, model gallery and diagnostic status. Native CI: Windows and Ubuntu × Python 3.11/3.12, plus installed-wheel browser and real media lanes. Pin CI action revisions, least privileges, no secrets exposed to untrusted PRs, no unbounded artifact sizes. Validate actual `pip check`, wheel contents and static assets, test docs commands; no dependency resolution based on unrestricted latest at release. Offline wheelhouse per OS/Python ABI; do not share Linux native wheels with Windows. Optional libSBML, RoadRunner, COBRApy, GillesPy2, Numba/CuPy must be selected by explicit extras or external path; verify licenses, dependencies and capabilities. Missing wheel on one platform blocks claiming that optional backend there. FFmpeg licensing depends on actual build; do not bundle without review. Maintain SPDX/CycloneDX inventory including JS assets, fonts, model/example data, native libraries and optional packages. Store third-party notices and original data provenance. Original code license recommendation Apache-2.0 subject to owner approval and existing repo license. No change of neighboring repo licenses.

### 8.4 Ecosystem interchange acceptance matrix

| Consumer | AetherBio owns | Consumer owns | Initial neutral packet / advanced gate |
|---|---|---|---|
| AetherLife | Well-mixed typed models and fit diagnostics | Spatial agent worlds, CA, evolution | Aggregate time/tick series with model and seed; K1 tests pinned format |
| AetherMathStudio | Biological domain, units and model semantics | Math expressions, educational scenes, general math | Phase/time arrays and figure metadata; K3 actual adapter |
| AetherGrid | Scientific simulation arrays and diagnostics | Tables and data authoring | Typed long CSV plus schema; K2 actual consumer test |
| AetherScholar | Evidence of model experiments | Sources, screening, claim evidence | Evidence packet with model hash, limitations and source refs; K4 actual adapter |
| AetherGraph | Reaction incidence and signed regulation semantics | Generic graph topology and algorithms | Stable node/edge table, bipartite identity; K3 native check |
| AetherMolecule | Abstract species IDs and amount/time modeling | Molecular structure/properties | Optional external molecular identity link only; K4 native check |
| AetherStatistics | Model-specific diagnostics and seeded replicates | Statistical inference, uncertainty and tests | Observation/replicate tables with provenance; K2 |
| AetherOptimization | Model and scientific bounds | Reusable optimization solver | Typed generic LP/fitting request; K4; no automatic hazardous optimization |
| AetherNumerics | Biological invariants and domain | Numerical infrastructure | Explicit ODE request/result with units and tolerances; K4 |
| Aether media engines | Recorded states, curves and evidence | Video composition and storytelling | SVG/PNG/MP4 plus frame mapping, K3 |

For every adapter record consuming project commit, schema version, mapping table, dropped/unsupported fields, roundtrip test, source/model/data hashes and actual observation. In absence of native schema, only neutral format is deliverable; native integration gate remains UNVERIFIED, not a fake successful import. Do not modify neighboring repositories. Integration does not require all projects installed; core should start without any.

## 9. AGENTS.md — complete initial instructions

Copy the following content into the root `AGENTS.md` only after inspecting any existing file and preserving stricter compatible instructions. Reconcile contradictions explicitly; never overwrite existing user-authorized constraints blindly.

```markdown
# AetherBio — agent contract

## Mission and authority
Implement the approved AetherBio Master Implementation Handoff on the requested target branch. A–F is the initial release; G–L requires an explicit expansion request. No changes to neighboring Aether repos, external publication, merge, release or irreversible operation without user authority. Inspect actual source, branch, CI and instructions before changes. A handoff is a specification, not verified implementation evidence. Preserve current successful work and use causal checkpoint recovery; do not restart a working repository from scratch.

## Scientific invariants
Use explicit units, stable species and reaction IDs, declared model family, fixed-volume semantics for core and separate deterministic concentration / integer-count stochastic modes. Never silently round count states, convert propensities, clip negative states, repair model topology, normalize conserved values, synthesize missing observations or label an unverified model as empirical. Respect S=B−A and catalyst incidence. Distinguish reaction events from consumption rates. Validate solver status, reached time, finite state, invariants and failure reasons; a success flag alone is insufficient. Report unknown, degenerate and nonunique results honestly. Preserve the no-clinical/no-real-pathogen/no-hazardous-engineering scope and use only benign abstract examples. No sequence design or wet-lab instructions.

## Engineering workflow
Use core-code-first: schema and scientific kernel, vertical CLI path, analysis, then editor/exports and packaging. Reuse NumPy/SciPy and mature qualified libraries; no mandatory GPU, paid API, Blender or cloud. Do not add premature infrastructure. SDK, CLI and browser share one calculation path. Browser edits validated by revision-aware API. Use typed Python, bounded resource limits, immutable results, atomic files, safe paths and no arbitrary executable model input. Keep optional backend imports isolated; missing optional dependency is explicit and never silently substituted.

## Evidence and testing
Track each subcampaign and requirement against exact revision, commands, environment, independent expected results, observed output and gate status. Implement independently authored analytic tests, property and adversarial tests; preserve minimized failures. Use scoped verification during work and full matrix for final qualification. Test native Windows/Ubuntu wheel installation, actual browser journeys, offline operation, numerical references and real video export where supported. No weakening thresholds, marking skipped core tests passed, fabricating benchmarks, claiming CI unseen or calling generated screenshots evidence. Reference harness from the handoff verifies expectations only, not the application. No cross-platform bitwise guarantee for floats; count invariants exact. Fix earliest cause then rerun dependent gates. Same-cause failure repeated three times without new evidence => BLOCKED, not infinite retry.

## Deliverables and handoff
Complete code, tests, docs, licenses, locked dependencies, editable examples and measured artifacts. For each checkpoint give branch/head, completed package IDs, unresolved gates, failures and next action. Use evidence states OPEN, VERIFIED, PARTIAL, UNVERIFIED, FAILED, N/A with rationale. No auto-merge or release. At F5 reconcile A–F evidence and qualify only supported scope; at L5 reconcile A–L and optional backend matrix. Keep native integration unverified if consumer inaccessible; provide neutral format. No unrelated refactor or framework change.
```

## 10. CLAUDE.md — complete initial instructions

```markdown
# AetherBio — Claude Code project instructions

Read AGENTS.md, the approved Master Implementation Handoff, current git status, relevant scientific contracts and active campaign ledger before implementation. These documents define hard requirements, scope and evidence. Do not read unrelated repositories or entire history repeatedly. Recover only the needed current checkpoints and contracts. Never modify a neighboring repo. Never commit, push, merge, tag, publish, install global dependencies or alter user settings without authority. Do not remove prior evidence or overwrite working results.

Execute the current authorized campaign in dependency order. Prefer small coherent patches with tests for the actual production path. Use pure typed numerical functions and established SciPy/NumPy solvers; preserve count versus concentration, units, reaction incidence, solver and model validity, reproducibility, cancellation and immutable revision semantics. All examples synthetic or benign. Do not expand to clinical inference, sequence design, harmful biological trait optimization or wet-lab protocols. No arbitrary eval or untrusted executable models.

Use explicit failure semantics. Distinguish solver termination, numeric validity, mathematical invariants, empirical support and actual evidence. Never fabricate results or benchmark claims, silently clip states or round counts, hide failures, modify scientific contracts to obtain green CI, or infer native adapter compatibility without testing. Use the independent reference harness and additional production-path tests. Stochastic validation uses predeclared moment criteria and exact integer conservation, not forced equal random sequences across engines. Use scoped tests while coding and full native CI for qualified release. Keep all optional packages and GPU isolated from core. Preserve Windows and Ubuntu native support, local-only runtime, actual UI and export functionality.

At each stop record exact current branch/head, completed subcampaigns, active prerequisites, observed tests and logs, blockers and next action. If interrupted, inspect branch and CI before continuing; do not resurrect superseded decisions or duplicate implementation. Treat green scoped checks as scoped evidence, not release readiness. If a necessary operation is unavailable, state it explicitly. Repeated same-cause failures require new evidence or a blocked disposition. Finish only the authorized A–F or G–L scope, do not declare v1.0 or research edition qualified before all required gates pass. User-facing progress concise; code and scientific evidence live in the repository.
```

## 11. Implementation and expansion prompts

### Initial execution prompt

```text
Execute the attached AetherBio Master Implementation Handoff end to end.
Activate Trillion Protocol.
Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and any other relevant available skills.
Target repository: https://github.com/SaridakisStamatisChristos/AetherBio
Inspect actual repository, current branch, existing code, instructions and CI before changes. Implement Campaigns A–F in full, all 30 subcampaigns A1–F5. Follow core-code-first. Reuse mature scientific libraries. Deliver a genuinely usable local-first, offline, CPU-capable computational systems-biology workstation on native Windows and Ubuntu, with SDK, CLI, editable experiments and exceptional scientific visualization. Preserve all mathematical, numerical, stoichiometric, count/concentration, unit, conservation, model-validity, provenance and reproducibility contracts. Keep examples benign and abstract; do not extend to clinical forecasts, pathogen-specific modeling, hazardous biological optimization or wet-lab protocols. Execute independent numerical reference, adversarial, regression and property tests. Use scoped verification in development and full native CI for integrated qualification. No placeholders, fabricated benchmarks, superficial functionality or weakened gates. Complete initial release requirements before declaring v1.0 qualified. Preserve G–L for subsequent expansion. Do not modify neighboring repositories.
```

### Subsequent expansion prompt

```text
Continue AetherBio from the actual qualified A–F revision and the attached Master Implementation Handoff. Activate Trillion Protocol. Use UCS-Pro R7, Trillion Developer++, Algorithm Foundry, Cognitive Expansion Operator v2.0, OmO Controller, Aether Synthesis, Adversarial Reviewer, Assurance Kernel and other relevant available skills. Target https://github.com/SaridakisStamatisChristos/AetherBio . Inspect current branch, CI, evidence ledger, existing release gates and native compatibility. Reconcile any incomplete core gate before expansion. Execute Campaigns G–L in dependency order, all 30 work packages G1–L5; preserve existing core contracts, immutable artifacts and optional dependency isolation. Qualify each advanced backend independently on its actual supported domain and platform. Respect benign abstract modeling scope, no real-world clinical forecasts or hazardous biological optimization. Use established libraries and neutral formats, inspect consuming repos read-only; do not modify them. Run scoped tests and then full integrated CI, independent numerical references, adversarial verification, actual browser/export checks and honest performance measurements. No fabricated evidence, hidden unsupported features or weakened gates. Preserve rejected experiments and explicit blockers. Close only verified scope, record exact remaining gaps and do not merge or publish without authorization.
```

## 12. Executed reference evidence and final specification audit

The following harness was executed locally in the handoff session, using independent analytic formulas and SciPy/NumPy calculations. It is not application code and should be retained under `verification/reference_handoff.py` or equivalent when implementing. Re-run it in the target environment, then build separate tests that call the actual production SDK/CLI. Do not assume matching library versions: the handoff environment is Python 3.13.5, while target qualification is Python 3.11/3.12. All numerical fixtures are abstract or benign synthetic systems. Optional libSBML, RoadRunner, COBRApy and GillesPy2 were not installed in the reference environment. Their standards interoperability, runtime, license and cross-platform qualification remain open. No application, repository, CI, benchmark or actual native OS qualification was performed.

**Reference correction ledger:** Initial run stopped at the enzyme implicit-integral check because a logarithmic residual amplified very small concentration errors near depletion. The scientific law was retained; the oracle was replaced with the equivalent analytic concentration `W(2 exp(2−2t))` for the specified fixture, where W is the principal Lambert W function, compared in concentration units with atol 1e-10 and rtol 1e-7. The first failure is retained as a lesson about ill-conditioned diagnostics, not concealed as a pass. Near depletion the original implicit equation can be checked on a well-conditioned interval or with a stricter scale-aware error budget when relative accuracy is the actual scientific objective. All 39 groups passed the second run. The fitting fixture checks a simple exponential reference and does not qualify future reversible-transfer or logistic fit implementations.

### 12.1 Reproducible reference script

```python
"""Independent reference calculations, not AetherBio implementation tests."""
import math, platform, sys
import numpy as np
import scipy
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import linprog, least_squares
from scipy.special import expit, lambertw
checks=[]
def check(name, value):
    if not bool(value): raise AssertionError(name)
    checks.append(name); print(f'PASS {len(checks):02d} {name}')
def near(a,b,atol=1e-8,rtol=1e-8): return np.allclose(a,b,atol=atol,rtol=rtol)
def ode(fun, y, t, method='DOP853'):
    s=solve_ivp(fun,(float(t[0]),float(t[-1])),y,t_eval=t,method=method,rtol=1e-10,atol=1e-12)
    assert s.success and s.t.size==len(t)
    return s.y
print('Python',sys.version.split()[0], 'NumPy',np.__version__,'SciPy',scipy.__version__,platform.platform())
t=np.linspace(0,10,101)
check('exponential decay closed form',near(ode(lambda t,y:-.2*y,[10],t)[0],10*np.exp(-.2*t)))
for n in [2.,20.,0.]:
    ref=np.zeros_like(t) if n==0 else 10/(1+(10/n-1)*np.exp(-.5*t))
    check(f'logistic N0={n:g}',near(ode(lambda t,y:.5*y*(1-y/10),[n],t)[0],ref))
check('logistic zero rate',near(ode(lambda t,y:0*y,[3],t)[0],3))
check('logistic equilibrium slopes',near([.5*(1-2*0/10),.5*(1-2*10/10)],[.5,-.5]))
# Lotka-Volterra positive and boundary states, dimensionless coefficients 1
lv=lambda t,z: np.array([z[0]*(1-z[1]),z[1]*(z[0]-1)])
z=ode(lv,[2.,.5],t)
h=z[0]+z[1]-np.log(z[0])-np.log(z[1])
check('LV first integral',np.max(abs(h-h[0]))<1e-8)
check('LV zero predator invariant',near(ode(lv,[1,0],np.linspace(0,2,21))[1],0))
check('LV equilibrium eigenvalues',near(np.sort_complex(np.linalg.eigvals([[0,-1],[1,0]])),[-1j,1j]))
check('singular symmetric competition',np.linalg.matrix_rank([[1,1],[1,1]])==1)
S=np.array([[-1,1],[1,-1]])
y=ode(lambda t,y:S@np.array([.4*y[0],.1*y[1]]),[2.,0.],t)
a=.4+1.6*np.exp(-.5*t)
check('reversible transfer analytic solution',near(y,[a,2-a]))
check('transfer conserved total',near(y.sum(axis=0),2))
check('unit time conversion',near(ode(lambda t,y:60*S@np.array([.4*y[0],.1*y[1]]),[2,0],t/60),y))
# Independent channel accumulation, no shared matrix multiplication oracle
rng=np.random.default_rng(42)
for i in range(100):
    A=rng.integers(0,3,size=(4,5)); B=rng.integers(0,3,size=(4,5)); v=rng.random(5)
    direct=np.array([sum(int(B[j,k])*v[k]-int(A[j,k])*v[k] for k in range(5)) for j in range(4)])
    assert near((B-A)@v,direct)
check('100 independent channel accumulation comparisons',True)
check('catalyst incidence and zero net',near(np.array([0,1,1])-np.array([1,0,1]),[-1,1,0]))
check('second-order event versus consumption',near(np.array([-2,1])*(.3*4**2),[-9.6,4.8]))
check('open-network column sum nonzero',np.sum([[1],[0]])==1)
enz=ode(lambda t,y:np.array([-1,1])*2*y[0]/(1+y[0]),[2,0],t)
check('enzyme-saturation total and nonnegative',near(enz.sum(axis=0),2) and np.min(enz)>=-1e-10)
check('enzyme analytic Lambert W solution',near(enz[0],lambertw(2*np.exp(2-2*t)).real,atol=1e-10,rtol=1e-7))
check('count combinatorial propensities', [math.comb(n,2) for n in [0,1,2,5]]==[0,0,1,10])
# Pure-death event-time construction independent of a channel selection engine.
N=20; reps=4000; tf=math.log(2); root=np.random.SeedSequence(4127)
counts=[]
for ss in root.spawn(reps):
    r=np.random.default_rng(ss); waits=r.exponential(1/np.arange(N,0,-1)); counts.append(N-np.searchsorted(np.cumsum(waits),tf,side='right'))
counts=np.array(counts); mean=counts.mean(); var=counts.var(ddof=1)
check('pure death 4000 replicate mean within five SE',abs(mean-10)<=5*math.sqrt(5/reps))
check('pure death 4000 replicate variance within 20 percent',abs(var-5)<=1)
print(f'  observed pure death mean={mean:.6f}, variance={var:.6f}; analytic 10, 5')
Q=np.array([[-.4,.4],[.1,-.1]])
p=np.array([1.,0.])@expm(Q*2)
check('two-state Markov transition analytic',near(p,[.2+.8*math.exp(-1),.8*(1-math.exp(-1))]))
check('Markov mass and nonnegativity',near(p.sum(),1) and np.min(p)>=0)
check('Hill half saturation and extremes',near(expit(np.array([-1000,0,1000])),[0,.5,1]))
x=(math.sqrt(5)-1)/2
check('Hill feedback analytic root',abs(1/(1+x)-x)<1e-14)
# Boolean truth-table update x'=not x,y'=x from zero.
state=(0,0); seq=[]
for _ in range(5): seq.append(state); state=(1-state[0],state[0])
check('synchronous Boolean transient and period',seq==[(0,0),(1,0),(0,1),(1,0),(0,1)])
# Abstract closed compartment linear limiting case, not a real-world disease forecast.
comp=ode(lambda t,z:np.array([0,-.2*z[1],.2*z[1]]),[90,10,0],t)
check('closed compartment no-transfer limit',near(comp,[np.full(len(t),90),10*np.exp(-.2*t),10*(1-np.exp(-.2*t))]))
check('closed compartment conservation',near(comp.sum(axis=0),100))
seir=ode(lambda t,z:np.array([-.1*z[0]*z[2]/100,.1*z[0]*z[2]/100,-.2*z[2],.2*z[2]]),[85,5,10,0],t)
check('latent compartment zero progression limit',near(seir[2],10*np.exp(-.2*t)) and near(seir.sum(axis=0),100))
# Stiff independent analytic modes.
for method in ['Radau','BDF']:
    tt=np.linspace(0,1,101); yy=ode(lambda t,z:-np.array([1.,1000.])*z,[1,1],tt,method)
    check(f'{method} stiff linear modes',near(yy,np.exp(-np.array([1.,1000.])[:,None]*tt),atol=1e-7))
a1=ode(lambda t,z:-.2*z,[2],np.linspace(0,3,31))[0,-1]
a2=ode(lambda t,z:-.5*z,[a1],np.linspace(3,5,21))[0,-1]
check('piecewise linear decay',near(a2,2*math.exp(-.2*3-.5*2)))
# Synthetic abstract steady flow, not biological design.
Aeq=[[1,-1,-1]]; bounds=[(0,10),(0,None),(0,None)]
r=linprog([0,-1,-1],A_eq=Aeq,b_eq=[0],bounds=bounds,method='highs')
check('synthetic flux LP optimum and residual',r.success and near(-r.fun,10) and near(np.array(Aeq)@r.x,0))
for i in [1,2]:
    c=np.zeros(3);c[i]=1; eq=[Aeq[0],[0,1,1]]
    lo=linprog(c,A_eq=eq,b_eq=[0,10],bounds=bounds,method='highs');hi=linprog(-c,A_eq=eq,b_eq=[0,10],bounds=bounds,method='highs')
    check(f'synthetic alternative flux {i}',lo.success and hi.success and near([lo.fun,-hi.fun],[0,10]))
# Benign analytic exponential fit with predetermined held-out times.
train=np.array([0.,1.,2.,3.]); obs=3*np.exp(-.4*train)
fit=least_squares(lambda p:3*np.exp(-p[0]*train)-obs,[.2],bounds=(0,2),gtol=1e-12)
check('synthetic decay fit',fit.success and near(fit.x,[.4],atol=1e-6))
J=np.column_stack([-train*3*np.exp(-.4*train)]*2)
check('redundant rates sensitivity rank one',np.linalg.matrix_rank(J)==1)
check('held-out prediction',near(3*np.exp(-fit.x[0]*np.array([4.,5.])),3*np.exp(-.4*np.array([4.,5.])),atol=1e-6))
print(f'REFERENCE PASS: {len(checks)}/{len(checks)} groups')
```

Run `python verification/reference_handoff.py` after installing the qualified scientific dependencies. Expected reference log from this handoff (not application tests):

```text
Python 3.13.5 NumPy 2.3.5 SciPy 1.17.0 Linux-6.18.64-x86_64-with-glibc2.41
PASS 01 exponential decay closed form
PASS 02 logistic N0=2
PASS 03 logistic N0=20
PASS 04 logistic N0=0
PASS 05 logistic zero rate
PASS 06 logistic equilibrium slopes
PASS 07 LV first integral
PASS 08 LV zero predator invariant
PASS 09 LV equilibrium eigenvalues
PASS 10 singular symmetric competition
PASS 11 reversible transfer analytic solution
PASS 12 transfer conserved total
PASS 13 unit time conversion
PASS 14 100 independent channel accumulation comparisons
PASS 15 catalyst incidence and zero net
PASS 16 second-order event versus consumption
PASS 17 open-network column sum nonzero
PASS 18 enzyme-saturation total and nonnegative
PASS 19 enzyme analytic Lambert W solution
PASS 20 count combinatorial propensities
PASS 21 pure death 4000 replicate mean within five SE
PASS 22 pure death 4000 replicate variance within 20 percent
  observed pure death mean=10.015500, variance=5.072528; analytic 10, 5
PASS 23 two-state Markov transition analytic
PASS 24 Markov mass and nonnegativity
PASS 25 Hill half saturation and extremes
PASS 26 Hill feedback analytic root
PASS 27 synchronous Boolean transient and period
PASS 28 closed compartment no-transfer limit
PASS 29 closed compartment conservation
PASS 30 latent compartment zero progression limit
PASS 31 Radau stiff linear modes
PASS 32 BDF stiff linear modes
PASS 33 piecewise linear decay
PASS 34 synthetic flux LP optimum and residual
PASS 35 synthetic alternative flux 1
PASS 36 synthetic alternative flux 2
PASS 37 synthetic decay fit
PASS 38 redundant rates sensitivity rank one
PASS 39 held-out prediction
REFERENCE PASS: 39/39 groups
```

### 12.2 Structural checker (executed on the actual campaign rows; repeat on Markdown)

```python
from pathlib import Path
import re
text = Path('AetherBio-Master-Implementation-Handoff.md').read_text(encoding='utf-8')
parts = re.split(r'^#### ([A-L][1-5]) — (.+)$', text, flags=re.M)
ids = parts[1::3]
assert ids == [f'{c}{i}' for c in 'ABCDEFGHIJKL' for i in range(1,6)]
seen = set(); ancestors = {}; edges = 0
for id, title, body in zip(ids, parts[2::3], parts[3::3]):
    match = re.search(r'^\*\*Dependencies:\*\* (.+)\.$', body, re.M)
    assert match, id
    deps = set(re.findall(r'\b[A-L][1-5]\b', match.group(1)))
    assert deps <= seen, (id, deps - seen)
    for field in ('Implementation requirements', 'Deliverables', 'Measurable acceptance', 'Evidence status'):
        assert re.search(r'^\*\*'+field+r':\*\* .+', body, re.M), (id, field)
    ancestors[id] = deps.union(*(ancestors[d] for d in deps))
    seen.add(id); edges += len(deps)
assert len(ancestors['F5']) == 29
assert len(ancestors['L5']) == 59
print(f'PASS {len(ids)} packages, {edges} dependency links, complete F5 and L5 closure')
```

### 12.3 Final disposition

Specification: structurally verified for exactly 60 packages, 182 directed prerequisite links, topological order, complete F5 closure (30) and L5 closure (60). Reference calculations: 39/39 groups passed after the documented diagnostic correction; 100 channel accumulation comparisons and 4000 independently constructed pure-death realizations included. Independent analytic concentration, conservation, matrix exponential, Boolean and generic LP fixtures observed. This is not a claim that the future AetherBio application is implemented or scientifically validated. Repository and native integration claims remain UNVERIFIED where inaccessible. The two-day schedule remains an ambition and cannot override acceptance criteria. No external workers or real OmO binary execution claimed. No target or neighboring repository changes were made.

Next action: user attaches this handoff in a fresh implementation session, executes A–F after inspecting actual target repository. Wave III specification sequence proceeds to AetherEconomics on Continue.
