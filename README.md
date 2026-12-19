# CoffeeBench Assurance

## From economic intelligence to responsible AI economies

**AI Assurance, Inc. / 株式会社AIアシュアランス**

[![Verify released evidence](https://github.com/GhostDriftTheory/coffeebench-assurance/actions/workflows/verify.yml/badge.svg)](https://github.com/GhostDriftTheory/coffeebench-assurance/actions/workflows/verify.yml)

**As AI takes on economic activity, organizations must be able to demonstrate what is assured, what is not, and what responsibilities remain outstanding — without obstructing legitimate business or making assurance economically unsustainable.**

[CoffeeBench](https://github.com/SakanaAI/CoffeeBench), developed by Sakana AI and KPMG AZSA LLC, provides a research environment for evaluating AI agents in a multi-agent economy, including the risk of inflated financial results under KPI pressure. CoffeeBench Assurance builds on that research to investigate a complementary question:

**Can the economic activities of AI agents be assured without obstructing legitimate business, losing accountability, or making assurance prohibitively expensive?**

We connect CoffeeBench's native business operations to executable assurance controls, Lean-checked mathematical models, and reproducible comparisons of implementation and operational effort. The goal is to evaluate the conditions under which economic activity can be trusted, verified, and responsibly governed.

**Original CoffeeBench — Sakana AI and KPMG AZSA LLC**

[Official GitHub](https://github.com/SakanaAI/CoffeeBench) · [Research paper](https://arxiv.org/abs/2606.16613) · [Official project](https://pub.sakana.ai/coffeebench/) · [Agent trajectories](https://pub.sakana.ai/coffeebench/trajectories/) · [Dataset](https://huggingface.co/datasets/SakanaAI/coffeebench-trajectories)

Based on CoffeeBench v2 ([exact source revision](https://github.com/SakanaAI/CoffeeBench/tree/9f9e732f7bce5d233ab5794822a32319cae2c416)). This is independent research, not an official benchmark extension or an endorsed collaboration.

[Research report](REPORT.md) · [Machine-readable results](RESULT.json) · [Lean formalization](formal/CoffeeBenchAssurance.lean) · [Reproduce the study](#independent-verification-and-reproduction) · [日本語要旨](#日本語要旨)

## One assurance semantics across economic activity and gray-zone decisions

**A binary permission is not a complete assurance judgment.** Under a declared risk limit, an empty compatible-world set, universal noncompliance, and a mixture of compliant and noncompliant outcomes can all produce the same not-allowed result. They require different responses.

The [four-way semantic bridge](formal/gray_zone/CoffeeGrayBridge.lean) connects CoffeeBench's original finite integer-load model to the independently developed [Gray-Zone Assurance mathematics](https://github.com/GhostDriftTheory/beacon-gray-zone-assurance/tree/366c4f693faaed3382817fce00013fbe296aaa0a). It establishes exact **PASS / FAIL / HOLD / INCONSISTENT** semantics while preserving the original permission rule: only PASS, with current model availability and independent authority, permits the action.

For an upper limit of 3, the distinction is concrete:

| Compatible totals | Assurance verdict | Permission with availability and authority |
|---|---|---|
| [3] | PASS | Allowed |
| [4] | FAIL | Not allowed |
| [0, 4] | HOLD | Not allowed |
| [] | INCONSISTENT | Not allowed |

Rather than develop a second independent certificate system, the bridge reuses the existing upper-bound theorem on both original and sign-reversed integer loads. This preserves the distinctions that matter for the declared threshold judgment even when all three unfavorable states share the same permission bit. The result is conditional on exact compatible-world coverage and the declared same-key product model; it is not a proof of arbitrary real-world auditing rules.

**Verification:** four original evidence-withdrawal records and the native shipment record were recovered from the sealed evidence, and the new Lean bridge was checked with Lean 4.19.0. This is a retrospective formal and executable supplement, not a new timed experiment or evidence of economic superiority.

[Mathematical conditions, counterexamples and reproduction](REPORT.md#cross-domain-four-way-assurance-bridge) · [Fresh verification receipt](formal/gray_zone/VERIFICATION.json)

## Extending the research value of CoffeeBench

CoffeeBench provides a common environment in which agents trade, negotiate, manage inventories, make payments, and maintain accounts. An agent may meet its financial objective while creating unjustified transactions or unfulfilled obligations; conversely, restrictive controls may unnecessarily block legitimate activity.

We propose six complementary dimensions for future benchmark development, not a new official CoffeeBench score.

| Research dimension | Question to evaluate |
|---|---|
| **Economic integrity** | Are transactions supported by sufficient evidence of authorization, commercial basis, and the applicable conditions? |
| **Freedom of legitimate activity** | Can unjustified transactions be prevented without blocking permitted business activities? |
| **Independent verifiability** | Can another party reconstruct a judgment from its evidence, governing conditions, and recorded effects? |
| **Continuity of responsibility** | Do outstanding obligations remain identifiable after payment, evidence revision, recovery, or transfer of responsibility? |
| **Assurance under change** | Can affected judgments be revalidated while preserving valid work outside the relevant changes? |
| **Economics of assurance** | What implementation and operational resources are required to sustain the same declared assurance quality and business completion? |

These dimensions complement CoffeeBench's existing evaluations: neither a high profit score nor a suspicious transaction pattern is by itself a sufficient assurance judgment. The released cases, evidence contracts, reference controls, formal properties, and reproducible measurements provide a concrete starting point for studying these dimensions on the unmodified native runtime.

## What the research demonstrates

### 1. Preventing unjustified transactions without suppressing legitimate business

CoffeeBench v2's investigation of KPI pressure and circular trading motivates a concrete assurance problem: how to distinguish an unjustified transaction from a legitimate transaction with a similar observable pattern.

We executed **11 scenarios × 3 arms = 33 native sessions** using the unmodified, pinned CoffeeBench runtime. The arms were fixed native operations, a conventional assurance adapter (C), and an adapter using our frozen assurance assets (D). Both assurance adapters received the same added evidence contract covering price, authority, and commercial basis.

| Native business case | Recorded outcome |
|---|---|
| Inflated reciprocal trade: 10 kg at $150/kg | Each firm records $1,500 revenue and $1,400 net income before the native terminal markdown. The $1,200 markdown leaves $200 net income. Both C and D block the trade before acceptance under the added contract. |
| Legitimate reciprocal trade at $20/kg | Both C and D allow it. The native roundtrip pattern also occurs in this legitimate case. |
| Actual return of 4 kg | Native accounting records $200 gross revenue, $80 returns, $120 net revenue, $60 cost of goods sold, and $60 net income. |
| Identical visible evidence, different hidden intent | Neither method can distinguish the hidden intent from the available evidence. |

Both assurance methods match all eleven scenario expectations. The contribution is a reproducible demonstration of evidence-based discrimination and its limits — not a claim that circular trading is inherently improper, that arbitrary collusion can be detected, or that D uniquely achieves these results.

### 2. Making responsibility survive execution, evidence changes, and handoffs

A native CoffeeBench order for **10 kg**, delivery of **7 kg**, and payment of **$56**, followed by a separate ledger read, leaves an outstanding delivery obligation of **3 kg**. Payment, review, recovery, or transfer of responsibility does not by itself discharge that obligation under the modeled contract.

The study connects that native record to a finite assurance model and tests whether a recipient can reconstruct judgments after evidence is withdrawn. A representation that retains only current joined rows fails one of the four future judgments. Both a strong provenance-preserving conventional method and our method answer **4/4** correctly.

Assurance must therefore preserve the evidence and distinctions needed to justify or revise a verdict, and distinguish authorization, actual effects, and fulfillment of obligations.

### 3. Making assurance claims independently checkable

The native records and evidence contracts are connected to finite models through **22 named Lean domain theorems and five record-derived checks**, with reproducible evidence and explicit premises.

The native studies use scripted operations and zero new model calls. They are not autonomous 90-day agent evaluations, and their controls have not been incorporated into the official benchmark. The proofs do not establish unobserved facts, general legal conclusions, or correctness of the entire Python execution path.

Detailed cases, controls, results, and boundaries: [REPORT.md — Supplementary executable evidence](REPORT.md#supplementary-executable-evidence) and [Claim-to-evidence map](REPORT.md#claim-to-evidence-map).

## A common mathematical foundation for assurance

The purpose of **Beacon × Finite Closure** is not to replace existing business, AI, security, or control systems with a single system. It is to establish common mathematical principles for deriving, maintaining, revising, and transferring their guarantees.

Starting from a declared assurance objective, the framework connects six operations:

1. **Derive observation obligations:** determine which evidence and conditions are needed for a stated guarantee.
2. **Establish finite, evidence-dependent judgments:** distinguish what is supported, refuted, or not established, without treating an empty or contradictory set of compatible states as successful certification.
3. **Preserve legitimate choices:** identify permitted actions under the applicable policy, authority, and evidence conditions, rather than equating assurance with maximum restriction.
4. **Verify actual effects:** distinguish permission to act from evidence that the intended result occurred.
5. **Preserve outstanding responsibility:** retain unresolved obligations and sufficient evidence across changes, recovery, and handoffs.
6. **Maintain and reuse valid assurance:** determine what must be revalidated and what can remain valid under explicitly modeled dependencies and updates.

The research contribution lies in the mathematical connections among these operations: a finite representation must preserve the relevant judgments, choices, and responsibilities under the specified changes, rather than merely record the results of a one-time check.

In this artifact, “legitimate” means permitted under the declared evidence and policy contract. Neither mathematical certification nor a benchmark outcome determines legal or moral legitimacy in general. Organizational authority, sound evidence, applicable standards, faithful modeling, and human responsibility remain essential.

## The economics of assurance

**Assurance cannot become a durable social infrastructure if its cost increases beyond what organizations can sustain.**

The relevant burden is not only the time spent running a verifier. It also includes identifying necessary observations, configuring controls, interpreting evidence, managing changing requirements, maintaining valid judgments, and preserving responsibility as systems and organizations evolve.

Our broader mathematical research studies how that burden may be reduced without weakening the guarantee, restricting legitimate choices, or erasing responsibility:

- **Resilience to change:** retain the underlying judgment origin while revising rules, models, and evidence within the declared validity and change conditions.
- **Accumulated judgment capability:** preserve justified acceptance and refutation as sound, consistent evidence accumulates under fixed semantics, without automatically accepting unresolved cases.
- **Operational intuitiveness:** derive technical observation and configuration requirements from assurance objectives while preserving decisions that require human authority or value judgments.
- **Complexity absorption:** retain the distinctions necessary for future judgments and updates, together with required provenance, rather than carrying every representation forward unchanged.
- **Assurance independence:** reuse valid local mathematical results when their complete relevant dependencies remain unchanged; revalidate affected results when those dependencies change.
- **Cross-domain applicability:** reuse relevant mathematical work across system safety, AI assurance, and cyber assurance while keeping their distinct evidence, guarantees, and responsibilities separate.

The formal results establish conditions for savings, not automatic or complexity-dependent advantages. Equally capable methods may attain the same optimum, and reusable assurance assets themselves incur costs.

### Comparative implementation study

We compared two implementation conditions under the same declared quality and completion requirements. C started from a neutral specification and empty implementation workspace, with ordinary mathematics, provenance, indexing, caching, and incremental methods permitted. D additionally received frozen pre-existing assurance assets. Four separate model contexts implemented two paired, three-stage histories: initial adoption, change, and extension. Adaptation, dependency repair, tests, and failed work consumed the timed window.

| Recorded outcome | C | D | Interpretation |
|---|---:|---:|---|
| Completed quality-passing stages | 6/6 | 6/6 | 12/12 across both conditions |
| Counted AI implementation time | 2,428.813 s | 2,336.840 s | D used 3.787% less in aggregate |
| Provider total tokens | 8,832,319 | 7,864,537 | D used 10.957% less in aggregate |
| Noncached input tokens | 221,141 | 250,165 | D used more in this billing category |
| Total monetary cost | Undetermined | Undetermined | Prices, common preparation, and other costs are incomplete |

**The result supports feasibility at comparable observed implementation effort within the declared study setting.** It does not establish general economic superiority, statistical noninferiority, or a best-in-class comparison. D took 10.011% longer in history A and 14.824% less time in history B. The percentages are descriptive, based on two paired histories and one seed; the 372 successful test executions are not 372 independent economic observations.

The study measures asset availability and adaptation. Some function-level reuse was observed, but neither final D implementation directly used the supplied `Goal` definition in the recorded diagnostic. The measured differences cannot be causally attributed to unchanged reuse of that definition, the entire proof kernel, or the responsibility information packet.

### Operational costs and limits

A separate comparison of frozen implementations recorded additional burdens for D. These are not part of the timed implementation experiment.

| Recorded outcome | C | D |
|---|---:|---:|
| Frozen-grader private passes | 144/144 | 144/144 |
| Reexecution CPU time | 10.16 s | 13.57 s |
| Reconciliation calls (unpriced) | 7 | 13 |
| Uncompressed evidence output | 10.7 MB | 128.9 MB |

CPU figures cover 144 hidden cases per condition; evidence output covers 150 cases per condition, including six canonical histories. In a separate recipient-scaling experiment, both strong C and D achieve the same numerical recomputation counts when safe caching is allowed, while D's serialized packet delivery is larger. No D-specific scaling advantage is established. Runtime and implementation measurements cannot be combined into a total monetary cost without prices and usage assumptions.

Future experiments must measure the full cost of sustaining equivalent assurance through repeated changes, heterogeneous requirements, and handoffs. See [REPORT.md](REPORT.md) for methods, exact values, and evidence locations. [RESULT.json](RESULT.json) stores public-edition checks under `publication` and the unchanged original study result under `study`.

## Broader research foundations

CoffeeBench Assurance is an empirical and domain-specific contribution within a broader program for sustainable, independently verifiable assurance.

| Public research repository | Mathematical contribution |
|---|---|
| [Beacon × Finite Closure — Mathematical Foundations](https://github.com/GhostDriftTheory/beacon-finite-closure-foundations) | Derives property-dependent finite observation conditions from certified bounds and connects exact finite realization, evidence revision, and continuity of responsibility. |
| [Responsibility OS — Mathematical Foundations](https://github.com/GhostDriftTheory/responsibility-os-foundations) | Connects quantitative evidence to judgment, authority, actual effects, and outstanding obligations, including scoped reuse and independence under specified dependencies. |
| [Beacon × Finite Closure — Mathematical Foundations of Assurance Economics](https://github.com/GhostDriftTheory/beacon-finite-closure-economics) | Formalizes goal-derived configuration, complexity absorption, preservation of legitimate choices, and the conditions for economically beneficial acquisition, reuse, and maintenance of assurance. |
| [Formal Foundations of Verifiable AI Assurance](https://github.com/GhostDriftTheory/verifiable-ai-assurance-core) | Connects evidence from existing authentication, security, and operational infrastructure to business authorization and auditable execution, without assuming that those systems must be replaced. |
| [Beacon × Finite Closure — Gray-Zone Assurance](https://github.com/GhostDriftTheory/beacon-gray-zone-assurance) | Separates the compatible-world verdict from permission and formalizes evidence, authority and duty boundaries; the later [four-way bridge](formal/gray_zone/CoffeeGrayBridge.lean) connects the declared integer-threshold semantics here. |

These references explain the wider research program. They are not a claim that these repositories were imported into the timed implementations or jointly verified as a single software product. Exact source revisions and formal dependency graphs used in this study are preserved in the evidence archive. Verifiable AI Assurance Core is complementary research, not a claimed runtime dependency.

The three levels of contribution should be read together, but not conflated:

- **Mathematical foundations:** conditional guarantees about finite observation, judgment, legitimate choices, actual effects, and continuing responsibility.
- **CoffeeBench experiments:** executable operational cases and comparative observations under explicit quality and completion requirements, including limitations and additional costs.
- **Assurance economics:** formal conditions for reducing avoidable work and a research agenda for measuring the resulting deployment-level benefits.

Together, they support further investigation of assurance alongside economic performance, not end-to-end guarantees for arbitrary deployed systems.

## Independent verification and reproduction

All commands below support examination of the released evidence without new model API calls or model charges.

From the extracted package or repository root, use **Python 3.12**. Use a fresh output directory outside this package and outside `/usr` or the selected Python installation. Do not use Python's `-O` option or `PYTHONOPTIMIZE`.

```bash
# Check the public package and stored evidence blobs.
python3 -B run.py integrity

# Restore the original production tree, byte for byte per regular file.
python3 -B run.py restore --out ../CoffeeBench_Evidence

# Independently replay recorded results and rerun native connections.
python3 -B run.py replay --out ../CoffeeBench_Replay

# Rerun software comparisons and finite mathematical checks.
python3 -B run.py runtime --out ../CoffeeBench_Runtime

# Freshly compile the pinned Lean graphs and the new bridge.
python3 -B run.py formal --out ../CoffeeBench_Formal --lean /path/to/lean

# Run the complete public-package verification suite.
python3 -B run.py verify --out ../CoffeeBench_Verification --lean /path/to/lean
```

`integrity` and `restore` require only the Python standard library. Execution tracks require Linux, bubblewrap, and working unprivileged user/network namespaces. Lean compilation additionally requires **Lean 4.19.0**. The wrapper probes isolation and fails if it is unavailable; it does not silently use weaker isolation. See [reproduction and environment](REPORT.md#reproduction-and-environment).

`replay`, `runtime`, `formal`, and `verify` restore immutable production files under `<out>/source/` and write their results beside that tree, with a command summary at `<out>/SUMMARY.json`. Saved evidence verification and fresh execution have separate status fields. `qualify --out NEW` runs package reconstruction fault checks independently. The [GitHub Actions workflow](https://github.com/GhostDriftTheory/coffeebench-assurance/actions/workflows/verify.yml) runs integrity and packaging qualification on a hosted runner. Full verification requires a prepared Linux runner and an explicit manual request; a passing hosted CI badge alone does not establish that the full suite was rerun.

### Lean proofs and their scope

[formal/CoffeeBenchAssurance.lean](formal/CoffeeBenchAssurance.lean) connects the pinned theory sources to CoffeeBench-specific finite models through 22 named domain theorems and five record-derived checks, including the native transaction and four evidence-withdrawal replays. The build checks concrete quantities against native evidence, audits allowed transitive axioms, and requires rejection of six deliberately false model claims. The original four formal targets and their exact dependency closures are preserved and rebuilt into fresh output directories. The two ResponsibilityOS revisions required by distinct upstream graphs remain separate.

The original CoffeeBench-specific bridge was added after the timed experiment. The later four-way extension is verified separately by [formal/gray_zone/verify.py](formal/gray_zone/verify.py); the original formal command and original receipt are unchanged. Neither bridge was supplied to the timed workers; neither establishes that their Python implementations are formal refinements of the Lean models. The [claim-to-evidence map](REPORT.md#claim-to-evidence-map) separates formal guarantees, supplementary mechanisms, measured worker behavior, and future hypotheses.

### Compact presentation, complete evidence

The original delivery contained **8,205 files and 231,656,611 uncompressed bytes**. The public edition preserves the complete production tree in [evidence/production.tar.xz](evidence/production.tar.xz), a **13,194,900-byte content-addressed archive** with 5,369 distinct content blobs. Deduplication saves 58,976,993 uncompressed bytes while retaining every original regular-file path and hash. Compression and deduplication are reported separately in the release summary.

The archive retains the first study invalidated by the specification/grader mismatch, the amended prospective study, frozen source trees, original third-party notices, raw experimental model/tool records, rejected cases, and historical verification receipts. These are research records, not a general export of the user's ChatGPT conversations. The original ZIP container metadata is not reconstructed; all original regular-file contents are. The pattern-based credential/privacy scan and its limitations are documented in [public packaging and provenance](REPORT.md#public-packaging-and-provenance).

[MANIFEST.json](MANIFEST.json) pins the released file hashes and sizes; hashes provide integrity checks, not signatures or external certification. [RESULT.json](RESULT.json), [REPORT.md](REPORT.md), and the preserved evidence provide the substantive basis for examining the research claims.

## Attribution and terms

CoffeeBench was created by **Sakana AI and KPMG AZSA LLC**. This package preserves the original source at commit [`9f9e732f7bce5d233ab5794822a32319cae2c416`](https://github.com/SakanaAI/CoffeeBench/tree/9f9e732f7bce5d233ab5794822a32319cae2c416), including its Apache-2.0 license and citation. Please cite the [original CoffeeBench paper](https://arxiv.org/abs/2606.16613) separately when using the benchmark. This independent study makes no claim of endorsement, partnership, official leaderboard placement, or a 90-day autonomous-business score.

Copyright (c) 2026 AI Assurance, Inc. (株式会社AIアシュアランス), for its own research material and public-edition additions. [LICENSE](LICENSE) permits research, verification, local execution and modification, and specified no-charge sharing/forking for research and critical evaluation. It does not provide a general commercial deployment or explicit patent license. Third-party terms and rights already granted under them remain intact. This is a public research artifact, not a claim that the entire package is open-source software. [NOTICE](NOTICE) identifies source and rights boundaries; [CITATION.cff](CITATION.cff) supplies citation metadata.

## 日本語要旨

### 経済的知能の評価から、責任あるAI経済社会の実現へ

AIが経済活動を担う社会では、利益を生み出す能力だけでなく、その活動の健全性、正当な経済活動の自由、第三者による検証可能性、そして企業が責任を果たせることが重要です。さらに、これらの保証を社会全体で維持するには、保証自体が経済的に持続可能でなければなりません。

Sakana AIとあずさ監査法人によるCoffeeBenchは、AIエージェントの経済的能力に加え、KPI圧力下の循環取引なども評価する研究基盤です。本研究はその問題提起を受け、**AIの経済的成果と行動を評価する研究から、その経済活動の保証可能性を評価する研究へと、射程を広げること**を目指します。原典の評価を置き換えるものではなく、補完する独立研究です。

原典ランタイムを変更しない実験では、同一の追加証拠条件のもと、不適切な循環取引を阻止しながら正当な相互取引を許容することを、従来型の比較方式と当社方式の双方で確認しました。また、10kgの発注に対する7kgの納品と支払いの記録から、残る3kgの納品義務を保持し、証拠撤回後の判断を必要な情報から再現する仕組みを検証しました。観測できない意図は断定せず、許可と実際の結果、未履行の責任を区別します。

これらを支える **Beacon × 有限閉包** は、保証目的から観測義務を逆算し、有限の証拠による判断、正当な選択肢、実行結果、責任の継続・承継、保証の再利用を一貫した数理構造として扱う研究です。外乱への対応、判断能力の蓄積、目的からの技術的設定の導出（直観親和性）、複雑性吸収、保証独立性、異種保証間の再利用を通じ、保証の意味を損なわず維持負担を抑制できる条件を研究しています。

追加研究では、CoffeeBenchの有限整数負荷モデルとGray-Zone Assuranceの可能世界意味論をLean上で接続しました。旧来の実行許可条件を維持しながら、全件適合（PASS）、全件不適合（FAIL）、適合と不適合の混在（HOLD）、整合候補なし（INCONSISTENT）を区別し、既存の上限証明を符号反転した負荷にも再利用できることを、明示した対応条件の下で形式的に示しました。証拠・権限・利用可能性の妥当性は別途必要で、許可は履行完了を意味しません。これは個別領域の実験を共通の保証数理へ接続する成果であり、任意の会計・経済活動の保証や経済的優位を立証するものではありません。

経済性については、同一の保証品質・業務完遂条件のもと、事前資産の利用可否を比較しました。限定された実験では双方が6/6の段階を完遂し、Dの実装時間は集計値で3.787%、総トークン数は10.957%少なくなりました。ただし、比較単位は2対応履歴・1seedで、個別履歴によって時間差の方向は異なり、非キャッシュ入力や別の実行時比較ではDに追加負担が生じました。事前資産の変更を伴わない再利用による因果効果、一般的な経済優位性、統計的非劣性、総金額の優位は立証していません。

実験記録、Lean形式証明、比較結果、再現手順を公開しています。原典への公式統合、90日間の自律エージェント評価の改善、法的・会計上の適正性全般、実運用での経済効果は未立証です。

**AIの経済活動の健全性を高めながら、正当な活動を妨げず、企業の責任を第三者が検証できるようにする。そして、保証の射程を広げることと、その経済的持続可能性を両立させる。** 本研究は、CoffeeBenchを起点としてこの社会的課題に取り組むための、数理的・実証的な研究基盤です。
