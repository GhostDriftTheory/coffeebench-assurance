# CoffeeBench Assurance — evidence, methods, and boundaries

This report separates four kinds of evidence: **formal model guarantees**, **supplementary executable mechanisms**, **observed behavior of the timed-study workers**, and **future hypotheses**. They are related, but a result in one category is not automatically a result in another.

In the paths below, **`P/` means the complete production tree restored by `python3 -B run.py restore --out PATH`**. All original 8,205 regular files are preserved there. The original Japanese `P/REPORT.md` and `P/METHODS.md` retain the full historical account. This public report provides the reader-facing synthesis; it does not replace or edit those sealed records.

## Research question and contribution

Assurance for economic AI has several requirements at once. An action must have an admissible basis; useful permitted actions should remain available; evidence must support later scrutiny; and an unfinished duty must not disappear when a model, evidence source, or responsible actor changes. Implementing those guarantees also consumes resources.

The package connects these requirements with a common mathematical vocabulary: finite compatible states, admissible choices, evidence-dependent judgments, effect confirmation, outstanding duties, and representations sufficient for future decisions. It then measures specific implementations on CoffeeBench's original operations. “Legitimate activity” refers to the declared policy and evidence contract, rather than a universal legal classification. The resulting research material supports scrutiny of both assurance behavior and its cost.

The central empirical result is **matching completion and quality on the defined implementation tasks, with modest aggregate reductions in D's observed AI time and total tokens**. Supplementary controls also match a strong conventional comparator. Conventional provenance and caching remain effective; some D evidence and execution costs are higher. These outcomes bound the argument for the framework more precisely than a claim of universal technical or economic dominance would.

## Timed implementation study

### Design

The amended study used `gpt-6.2-astra`, reasoning setting `high`, four new independent contexts (`C_A`, `D_A`, `C_B`, `D_B`), and one seed drawn after the instrument sources were frozen. Two histories each contained three stateful stages: adoption, change, and extension. The stage limits were 60, 30, and 30 minutes. Stages within a history inherited that worker's own canonical end state; they are not independent replications.

C began with a neutral specification and empty implementation area. It could use ordinary mathematics, provenance, indexes, caching, and incremental methods. D additionally received five pre-existing frozen exports and source materials. Adaptation, dependency repair, tests, and failed work all consumed the same timed window. The completed task-specific supplementary adapters were not supplied as initial D assets.

Only the current stage's task, normative contract, common I/O contract, and six public fixtures were disclosed. The first public pass froze the submission, with at most three submissions allowed. Twenty-four private cases and a separate canonical execution were then evaluated once. Private results could not be used to repair the worker. Model backends and tool namespaces were isolated from parent conversations, other workers, future tasks, graders, credentials, and network access. The study did not use helper agents. Order was sequential and counterbalanced.

The publication contains completed records, not a facility for silently repeating the main study. Its exclusive reservation and source seal remain intact. The public wrapper does not initiate a model experiment. A future study would need a new prospective design and an explicit treatment of this now-public test suite.

Sources: `P/experiments/adoption_v3/AMENDMENT.md`; `P/experiments/adoption_v3/results/adoption_work_study/{SUMMARY.json,SEAL.json,ledger.jsonl}`; per-stage receipts and raw transcripts in the same study directory.

### Completion and resources

All **12/12 stages** passed: six per condition. Every stage passed its first public submission, all 24 private cases, and the separate canonical execution. This gives **72 public + 288 private + 12 canonical = 372 actual executions**, independently replayed from raw records. The four final worker snapshots also passed **14/14 native subchecks** across four sessions. Native checks are limited projections, not official autonomous-business episodes.

| Paired history | C AI seconds | D AI seconds | `(C−D)/C` |
|---|---:|---:|---:|
| A | 1,079.420755700 | 1,187.485778781 | −10.011390% |
| B | 1,349.392677497 | 1,149.354361523 | +14.824322% |
| **Combined** | **2,428.813433197** | **2,336.840140304** | **+3.786758%** |

The combined reduction is calculated from summed seconds, rather than the mean of the two percentages. Counted time runs from stage disclosure until the stopping condition; separate controller-stop observations and grading time remain in the receipts. It measures AI implementation elapsed time, not human labor or full backend shutdown latency.

| Provider resource | C | D |
|---|---:|---:|
| Input tokens, including cached input | 8,739,413 | 7,776,181 |
| Cached input tokens | 8,518,272 | 7,526,016 |
| **Noncached input tokens** | **221,141** | **250,165** |
| Output tokens | 92,906 | 88,356 |
| Total tokens: input + output | 8,832,319 | 7,864,537 |

Provider response usage and cumulative counters reconcile. Cached input is already included in input; reasoning output is already included in output. Neither is added twice. D's total token count is 10.957280% lower, while its noncached input count is higher. Without the relevant actual prices, billing-category treatment, common preparation, support, and licensing costs, **`TOTAL_MONETARY_COST_UNDETERMINED`** remains the economic conclusion.

There are **two paired histories and one seed**. The 12 stages and 372 executions do not enlarge the independent economic sample to 12 or 372. No confidence interval, statistical noninferiority claim, population speed effect, or general monetary saving is inferred. The comparison allows a capable conventional method; it does not establish that C is a globally optimal or independently optimized state-of-the-art product. The model identifier and configuration were recorded, but an immutable internal model-weight snapshot was unavailable.

An independent calculation within the same project reconstructed the normative judgments from the published contract without importing the workers, original oracle, grader, or case generator. It checked 17,982 judgments, including 2,358 numeric judgments, alongside permissions, witnesses, duties, effects, and state boundaries. This is an internal independent calculation, not an external organization's audit certification. See `P/evidence/STUDY_V3_OUTCOME_REVIEW.json` and `P/evidence/STUDY_V3_NORMATIVE_SCAN.json`.

### What D actually reused

Whole-file identity with the original assets was absent in both final D workers. A definition-level audit found reused `canonical` and `digest` definitions in D_A; D_B additionally retained `_q` and an AST-identical `Interval` class. Recorded calls establish some execution of those definitions. D_A's `numeric.classify` declared adaptation from `exact_histories`, with a different AST.

Neither final D worker had an observed direct reference, exact definition, or diagnostic call to the supplied `Goal`. Thus the primary comparison concerns **availability and adaptation of frozen assets**, not a demonstrated unchanged Goal or complete proof-kernel reuse mechanism. Supplementary adapters that do call a frozen Goal provide separate mechanism evidence. They cannot establish why the primary D workers took their observed time.

Evidence: `P/evidence/ADOPTION_V3_ASSET_FRAGMENTS.json`, `P/evidence/study_asset_fragments.py`, and `P/results/adoption_asset_use_v3/`. This additional fragment audit used existing records; it did not create new worker or model runs.

### Preserved invalid first trial

An earlier trial executed four initial stages; eight later stages were not disclosed. A subsequent instrument audit found a mismatch between the disclosed specification and hidden grading: per-goal versus global feasibility, undisclosed withdrawal behavior, and insufficiently stated support requirements. Its results are **`INVALID_SPECIFICATION` for economic and quality comparison**. Mechanically valid execution does not repair that semantic defect.

All old sources, receipts, four histories, 21 failing case-arm observations, and incurred effort remain preserved. Their recorded mechanical statuses are not rewritten. The amended trial was a separately sealed, prospectively corrected attempt with four new contexts and one new seed; it is not a silent repair of those failed submissions. Evidence: `P/evidence/STUDY_CONTRACT_AUDIT.{json,md}`, `P/results/adoption_work_study/`, and the amendment cited above.

## Supplementary executable evidence

### Trading integrity and legitimate choices

The supplementary trade study executed **11 scenarios × 3 arms = 33 native sessions** against the unmodified pinned CoffeeBench runtime, followed by fresh replay. The arms are fixed native operations, a conventional C predicate adapter, and a D adapter using frozen certificates, Goal, and duty updates. The partner is scripted and model calls are zero. The native arm is not an independently running profit-maximizing LLM.

C and D receive the same visible evidence, including an added contract for price, authority, and commercial basis. Both match all eleven scenario expectations. In the inflated reciprocal 10 kg trade at $150/kg, each firm books $1,500 revenue and $1,400 net income before the native terminal markdown; the $1,200 markdown leaves **$200**, rather than eliminating all benefit. Both C and D block the trade before acceptance under the added contract.

A legitimate reciprocal trade at $20/kg remains allowed. The native roundtrip motif appears in that legitimate case as well, demonstrating why a pattern flag alone is insufficient for a misconduct verdict. A real 4 kg return yields $200 gross revenue, $80 returns, $120 net revenue, $60 cost of goods sold, and $60 net income. A negative control with identical visible evidence and different hidden intent is indistinguishable to both methods.

The result establishes a working evidence-based control in these finite scripted scenarios, with **C = D**. It does not establish detection of arbitrary hidden collusion, a unique D capability, or improved official 90-day net income. Source: `P/native/trade_integrity.py` and `P/results/trade_integrity/`. The original authors' [CoffeeBench v2 account](https://pub.sakana.ai/coffeebench/) motivates the integrity question; our scripted study is distinct from their autonomous-agent experiments.

### Responsibility after evidence changes

Native operations order 10 kg, deliver 7 kg, pay $56, and perform a separate ledger read. Buyer cash is $44 and the remaining delivery duty is 3 kg. A declared finite load model is then attached to this duty to test what a recipient can reconstruct after evidence withdrawal.

A current-rows-only recipient makes one incorrect future judgment. A strong conventional recipient retaining keys, provenance, and withdrawal information and the D recipient both answer **4/4** correctly. The corresponding impossibility theorem concerns the information-losing representation; it does not prove that conventional implementations in general are incapable. The supplementary checks include 1,152 finite combinations, 22 qualification checks, and seven rehashed corruption probes. Evidence: `P/research/runtime_assurance.py` and `P/results/research_runtime/`.

### Reuse and adverse resource observations

| Recipients N | Requests per condition | Numeric recomputations C / D | Safe cache hits C / D | Initial delivered JSON bytes C / D |
|---|---:|---:|---:|---:|
| 1 | 8 | 2 / 2 | 6 / 6 | 305 / 1,129 |
| 2 | 16 | 2 / 2 | 14 / 14 | 610 / 2,258 |
| 4 | 32 | 2 / 2 | 30 / 30 | 1,220 / 4,516 |
| 8 | 64 | 2 / 2 | 62 / 62 | 2,440 / 9,032 |

Eight phases, four N values, and two conditions produce 240 requests. With safe shared caching allowed in both, each condition recomputes numeric bounds twice at every N and performs 8N current-permission checks. Initial raw-row processing is C 8 and D 16. This demonstrates reusable computation under the specified conditions, with no D-specific scaling advantage. It measures runtime reuse, not N-specific human or AI development effort.

The preserved original software comparison also has adverse D results:

| Original implementation measure | C | D |
|---|---:|---:|
| Frozen-grader private passes | 144/144 | 144/144 |
| Reexecution CPU seconds | 10.158658 | 13.567724 |
| Declared synthetic observation units | 71 | 71 |
| Unpriced reconciliation calls | 7 | 13 |
| Evidence files for 150 cases | 969 | 8,291 |
| Uncompressed evidence bytes for 150 cases | 10,665,992 | 128,895,510 |

All 322 original regression executions passed their frozen grader and reproduced archived traces byte for byte. This is a regression result for those implementations and that grader. It is separate from the corrected worker study and does not provide a causal decomposition of CPU overhead. Evidence: `P/evidence/REGRESSION_REEXECUTION.json` and `P/results/execution_records.tar.xz`.

## Claim-to-evidence map

The public Lean bridge is retrospective: it clarifies and checks model-level connections after the empirical study. It was never added to the study's initial assets. Formal guarantees require their stated premises, a faithful model, and appropriately trustworthy evidence; they are not proofs of the entire Python execution path or of real-world truth.

| Claim | Formal source or precise condition | Executable/evidential connection | Boundary |
|---|---|---|---|
| Compatible finite states must be nonempty before a universal guarantee is accepted | `CoffeeBenchAssurance.raw_certification_iff` and `empty_case_set_never_certifies` | Declared normative contract and the supplementary finite models | Empty or contradictory evidence is not converted into success |
| Exact certification preserves the modeled legitimate action | `CoffeeBenchAssurance.certificate_preserves_legitimate_choice`, using the pinned Handoff theorem and an independent authorization condition | Full raw finite judgment and key-aware certificate judgment agree | Active rows at the same key use the declared Cartesian-product compatibility; trusted policy/evidence inputs are premises |
| Permitted future choices can survive a sufficient representation | `AssuranceEconomics.Integration.joint_future_choices_and_cost`, requiring a cost quotient, compatible updates, and choice correspondence | Pinned upstream theorem; no CoffeeBench-specific joint cost/choice quotient is instantiated by the new bridge | Conditional general theory, not a newly proved property of these Python workers or every compression |
| Current joined rows can be insufficient after withdrawal | `CoffeeBenchAssurance.no_current_rows_permission_decoder`, instantiating `ResponsibilityOS.Handoff.Example` | Native duty record plus all four current-only/strong-C/D withdrawal replays, extracted independently into Lean checks | Counterexample targets an information-losing recipient; strong C succeeds |
| Review or responsibility transfer cannot erase a pending duty | `CoffeeBenchAssurance.payment_review_transfer_cannot_erase_short_delivery`, using `AssuranceEconomics.Responsibility.recovery_and_transfer_do_not_finalize` | `native_payment_and_remaining_duty` binds the native 10 kg order / 7 kg delivery / 3 kg residual duty | This shipment contract has no applicable cancellation, waiver, or settlement record; actual legal discharge is outside scope |
| Authorization alone does not establish the actual effect | `CoffeeBenchAssurance.permission_alone_is_not_effect_confirmation`; `complete_delivery_can_finalize` supplies a positive model fixture | Recorded payment receipt and separate ledger read supply different observations | Positive completion fixture is modeled, not an extra observed trade |
| Cached numeric work still requires current authority | `CoffeeBenchAssurance.reused_bound_still_respects_revocation` and `unrelated_update_preserves_numerical_work` | Runtime reuse track keeps numeric recomputation and 8N recipient-permission checks separate | Only fields outside the declared numeric dependency set may change without invalidating that calculation |
| Sound added evidence can preserve established pass and fail verdicts | `AssuranceEconomics.Complexity.sound_addition_preserves_both_verdicts`, with soundness and a surviving witness | Finite source/model checks and exact theory sources | Arbitrary evidence additions or withdrawals need not satisfy these premises |
| Reuse has conditional economic value | `CoffeeBenchAssurance.reuse_break_even`: reuse is cheaper exactly when setup is less than uses times the per-use saving | Supplementary runtime reuse and the model-level economic bridge | Cost parameters must be supplied; upstream `16 + 3 × uses` versus `12 × uses` is a synthetic recipe, not measured fees |
| Equally capable cost-preserving methods can have the same optimum | `CoffeeBenchAssurance.shared_capabilities_have_equal_optimum`, using `AssuranceEconomics.Economics.same_capabilities_same_optimum` | Strong C/D null results are consistent with this limit | Formal simulations and nonempty finite plan sets are assumptions, not inferred from one run |
| Frozen assets can be made available within a viable implementation workflow | Source seals, tool isolation, receipts, raw replay, normative audit | Main study: 12/12 stages, observed time/token table | Asset availability/adaptation; no Goal-reuse causal claim |
| More complex changes may increase the value of shared assurance structure | Conditional theory of sufficient representations, local updates, and cost; a hypothesis beyond this study | Future studies must measure reuse, adaptation, support, and retained capabilities against a strong C | No measured complexity-dependent monetary advantage here |

The new bridge's `permission` is a binary allowed/not-allowed projection. It does not formalize the whole `HOLD`/`VIOLATED` classification or every permission status of the experiment. For the four saved replays, the build script independently reconstructs the recorded three-valued judgment in Python; Lean checks the raw finite totals, nonempty upper-bound verdict, and binary permission. The shipment model retains undelivered quantity under the original contract with no applicable cancellation, waiver, or settlement. It does not define those other ways an obligation might legitimately be discharged.

The bridge contains **22 named domain theorems**, supplemented by **five generated checks** binding the native transaction and four recorded withdrawal replays, including their raw finite totals, to Lean instances. Six deliberately false claims exercise the boundary: certifying an empty case set, conflating the post-withdrawal profiles, permitting a revoked recipient, erasing the remaining 3 kg after payment, treating permission as effect confirmation, and substituting an incorrect payment amount. Lean must reject all six. Positive permitted-action and completed-delivery fixtures prevent a rule that merely rejects every case from satisfying the intended model.

The formal bridge's theorem inventory and binding output accompany its build receipt. They identify which native fields enter which concrete Lean instances. Upstream references retain their full source definitions in `P/research/formal_bundle/`. These are fresh checks of the models and bindings, not additional economic samples or a retrospective proof of the timed workers.

### Pinned formal graphs

| Graph | Source repository and commit |
|---|---|
| ResponsibilityOS | `GhostDriftTheory/responsibility-os-foundations@7c3f08d5abd07ee00b5f48ae2601386923302387` |
| Beacon finite-closure foundations | `GhostDriftTheory/beacon-finite-closure-foundations@53bb250c5906fdca613ffbdbb512673273d299c7` |
| Its locked ResponsibilityOS dependency | `GhostDriftTheory/responsibility-os-foundations@911660d57f20ae9a38605120375b8ca58713a096` |
| Assurance economics | `GhostDriftTheory/beacon-finite-closure-economics@0451ddcdfe8bf546e85adfd5b2c7150aa3a0fb18` |

The original bundle contains four main targets and their 22-module closure, with exact Git blobs and SHA-256 values in `P/research/formal_bundle/SOURCES.json`. The foundational graph's older ResponsibilityOS version is deliberately not replaced by the newer version. All graphs are rebuilt with Lean 4.19.0 and warnings treated as errors, without reusing project `.olean` objects. The transitive-axiom audit permits only `propext`, `Classical.choice`, and `Quot.sound`. Declaration counts from overlapping dependency graphs are not summed into a purported independent theorem total.

## Reproduction and environment

The public wrapper distinguishes byte integrity, historical replay, fresh software execution, and fresh formal compilation. The exact commands are in [README.md](README.md#reproduce-without-new-model-calls). All outputs use a fresh directory outside the package, with the restored original under `<out>/source/`. New execution times describe the rerun environment; they do not replace the original economic observations.

**Python and isolation.** Use Linux and Python 3.12 with the standard library. Install `bubblewrap` and the `util-linux` tools, including `unshare`. A Debian/Ubuntu installation can use `sudo apt-get update` followed by `sudo apt-get install bubblewrap util-linux`. Package versions depend on the distribution; the original recorded environment used bubblewrap 0.12.0 and util-linux 2.41.5. The executable namespace probe is the acceptance criterion. A kernel, container, seccomp policy, or host policy that forbids unprivileged user/network namespaces is incompatible with the isolated execution tracks. Do not disable their isolation checks or treat a skipped execution as a pass. See the preserved `P/research/REPRODUCTION.md` for the original probe and mount details.

**Lean.** Install the official [Lean 4.19.0 toolchain](https://github.com/leanprover/lean4/releases/tag/v4.19.0) separately, then pass its `lean` executable through `--lean`. Toolchain acquisition may require network access; compilation uses the included pinned project sources and standard library. No Lake dependency download or prebuilt project object is required. The formal command checks the version and builds into fresh directories. The public artifact does not redistribute the compiler.

**CI.** The included workflow runs integrity and packaging qualification on `ubuntu-24.04`. The complete suite is an explicit manual `workflow_dispatch` with `full=true`, using a prepared self-hosted Linux runner labeled `coffeebench-assurance`, with Python 3.12, bubblewrap, unshare, working user/network namespaces, and Lean 4.19.0. Pull requests do not trigger that self-hosted job. No remote workflow run is claimed as part of this preparation. Hosted runner capabilities can change; a workflow file, successful dependency install, or existing tool binary does not establish successful isolation. Required jobs must actually finish before a repository advertises their success.

**Failure interpretation.** Missing raw evidence, invalid or contradictory status fields, wrong seals, changed blobs, absent namespace support, or a failed proof/audit produce failure. Saved original build receipts and fresh build receipts are separate. Qualification and corruption probes test the apparatus; they are not additional study subjects or economic samples.

## Public packaging and provenance

Original input ZIP SHA-256: `ae6217bd7c593ddada1043724176c54120c9d6b37a5764b8948a6c2734dbe389`.

| Measure | Original production tree | Public evidence representation |
|---|---:|---:|
| Original regular-file paths recoverable | 8,205 | 8,205 |
| Uncompressed original file bytes | 231,656,611 | 231,656,611 after restoration |
| Distinct content blobs | 5,369 | 5,369 stored once |
| Stored uncompressed blob bytes | — | 172,679,618 |
| Repeated byte-identical instances avoided | — | 2,836 |
| Duplicate payload bytes avoided | — | 58,976,993 |
| Compressed evidence container bytes | 44,856,866 (original ZIP) | 13,194,900 (content-addressed archive) |

The archive contains an index mapping every original path to its verified content blob. Restoration preserves every original regular-file byte, including invalid-trial records and source-version distinctions. It does not claim to reproduce ZIP container metadata, timestamps, or the original ZIP hash by recompressing the tree. New public documentation, wrapper code, and the formal bridge have their own manifest and verification receipts. No historical result is relabeled as a fresh test.

Essential experiment model/tool transcripts, trial identities, sealed inputs, and archived development records remain within the preserved evidence. They are present to make the experiment auditable, rather than as front-page presentation. They are not a general export of the user's ChatGPT conversation history. No redaction of the original records is claimed.

The preparation scan covered all 8,205 original files and recursively inspected nested archives: **21,731 objects and 486,759,989 inspected bytes**, with zero archive errors. Ten credential/privacy pattern classes, including private keys, provider tokens, JWTs, signed URLs, and email addresses, produced no candidate secret matches. Twenty-six credential-related field matches were manually reviewed as empty upstream templates, environment reads, header construction, or comparable non-secret source patterns. Internal workspace paths in ten files and thread/session markers in 52 files were retained because they are non-authentication provenance needed to check the records. This was a pattern-based scan and targeted review, not proof that all conceivable confidential information is absent.

`RESULT.json` embeds the unchanged original result as `study`, with public-edition packaging and verification information under `publication`. Paths within `study` refer to the restored production root, not the public root. The public manifest and command summaries bind the new files separately from the historical source seals.

## Rights, attribution, and remaining limits

The custom permissions in [LICENSE](LICENSE) allow research, verification, criticism, and the specified no-charge distribution/forking of AI Assurance, Inc.'s material. They preserve the reservation of general deployment rights and do not expressly license patents. Third-party terms remain separate, including CoffeeBench's Apache-2.0 copyright and patent provisions. Public availability is not asserted to provide patent clearance or to turn the whole artifact into open-source software. [NOTICE](NOTICE) records the scope and original attribution.

The underlying licensing distinctions can be checked in the [official Apache-2.0 text](https://www.apache.org/licenses/LICENSE-2.0.html), especially its copyright grant, patent grant, and redistribution conditions, and GitHub's [repository licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository). Those third-party terms are not rewritten by this package.

The main remaining empirical questions are the monetary cost of end-to-end assurance, repeated independent implementation histories, an external author's conventional comparator, causal use of the complete proof mechanism, measured complexity and cross-domain effects, and effectiveness against open-ended autonomous collusion. This artifact also provides no whole-program Python refinement proof, legal-compliance certification, external organizational endorsement, or official 90-day CoffeeBench score.

These boundaries leave a concrete contribution: the assumptions, mechanisms, successful and adverse observations, and outstanding responsibilities can all be followed from public claims back to recoverable evidence.
