import CoffeeBenchAssurance
import GrayZone.Core

/-!
# CoffeeBench × Gray-Zone: finite threshold bridge (2026-12-17)
Reproduce verification with verify.py and the pinned repositories; see REPORT.md.
Original definitions remain in their pinned repositories. This is a model-level
extension for integer loads, not a refinement proof of the Python runtime.
-/
namespace CoffeeGrayBridge
open ResponsibilityOS.Handoff

inductive Verdict where
  | pass | fail | hold | inconsistent
  deriving DecidableEq, Repr

def negTotals (xs : List Int) : List Int := xs.map (fun x => -x)

-- Only for the paired exact checks constructed below. Arbitrary/untrusted pairs
-- are not a supported input interface (e.g. two positive universal checks).
def fromChecks (p n : Option Bool) : Verdict :=
  if p = none then .inconsistent
  else if p = some true then .pass
  else if n = some true then .fail
  else .hold

def classify (limit : Int) (xs : List Int) : Verdict :=
  fromChecks (rawVerdict limit xs) (rawVerdict (-limit - 1) (negTotals xs))

theorem raw_none_iff (limit : Int) (xs : List Int) :
    rawVerdict limit xs = none ↔ xs = [] := by
  cases xs <;> simp [rawVerdict]

-- Integer threshold: x > L iff -x ≤ -L-1. Equality belongs to PASS.
theorem negative_check_iff (limit : Int) (xs : List Int) :
    rawVerdict (-limit - 1) (negTotals xs) = some true ↔
      xs ≠ [] ∧ ∀ x ∈ xs, limit < x := by
  rw [CoffeeBenchAssurance.raw_certification_iff]
  constructor
  · rintro ⟨hn, h⟩
    refine ⟨?_, ?_⟩
    · intro he
      subst xs
      exact hn rfl
    · intro x hx
      have hmem : -x ∈ negTotals xs := List.mem_map.mpr ⟨x, hx, rfl⟩
      have hv := h (-x) hmem
      omega
  · rintro ⟨hn, h⟩
    refine ⟨?_, ?_⟩
    · cases xs with
      | nil => exact False.elim (hn rfl)
      | cons x rest => simp [negTotals]
    · intro y hy
      have hm : y ∈ xs.map (fun x => -x) := hy
      rcases List.mem_map.mp hm with ⟨x, hx, rfl⟩
      have hv := h x hx
      omega

theorem checks_exclusive (limit : Int) (xs : List Int)
    (hp : rawVerdict limit xs = some true)
    (hn : rawVerdict (-limit - 1) (negTotals xs) = some true) : False := by
  have p := (CoffeeBenchAssurance.raw_certification_iff limit xs).mp hp
  have n := (negative_check_iff limit xs).mp hn
  cases xs with
  | nil => exact p.1 rfl
  | cons x rest =>
    have a := p.2 x (by simp)
    have b := n.2 x (by simp)
    omega

-- Exact, mutually exclusive four-way classification, for every finite list.
theorem classification_spec (limit : Int) (xs : List Int) :
    (classify limit xs = .inconsistent ↔ xs = []) ∧
    (classify limit xs = .pass ↔ rawVerdict limit xs = some true) ∧
    (classify limit xs = .fail ↔ rawVerdict (-limit - 1) (negTotals xs) = some true) ∧
    (classify limit xs = .hold ↔ xs ≠ [] ∧
      rawVerdict limit xs ≠ some true ∧
      rawVerdict (-limit - 1) (negTotals xs) ≠ some true) := by
  by_cases h0 : xs = []
  · subst xs
    simp [classify, fromChecks, rawVerdict, negTotals]
  · have hz : rawVerdict limit xs ≠ none :=
      fun h => h0 ((raw_none_iff limit xs).mp h)
    by_cases hp : rawVerdict limit xs = some true
    · have hn : rawVerdict (-limit - 1) (negTotals xs) ≠ some true :=
        fun h => checks_exclusive limit xs hp h
      simp [classify, fromChecks, hz, hp, hn, h0]
    · by_cases hn : rawVerdict (-limit - 1) (negTotals xs) = some true <;>
        simp [classify, fromChecks, hz, hp, hn, h0]

-- Values are a quotient of compatible worlds for this threshold property only.
def worlds (xs : List Int) : Set Int := {x | x ∈ xs}
def good (limit : Int) (_ : Unit) (x : Int) : Prop := x ≤ limit

theorem worlds_nonempty_iff (xs : List Int) :
    (worlds xs).Nonempty ↔ xs ≠ [] := by
  constructor
  · rintro ⟨x, hx⟩ he
    subst xs
    have h : x ∈ ([] : List Int) := hx
    simp at h
  · intro h
    cases xs with
    | nil => exact False.elim (h rfl)
    | cons x rest =>
      refine ⟨x, ?_⟩
      change x ∈ x :: rest
      simp

theorem inconsistent_gray_iff (limit : Int) (xs : List Int) :
    classify limit xs = .inconsistent ↔ ¬(worlds xs).Nonempty := by
  rw [(classification_spec limit xs).1, worlds_nonempty_iff]
  classical
  simp

theorem pass_gray_iff (limit : Int) (xs : List Int) :
    classify limit xs = .pass ↔ GrayZone.Core.Guaranteed (worlds xs) (good limit) () := by
  rw [(classification_spec limit xs).2.1, CoffeeBenchAssurance.raw_certification_iff]
  change (xs ≠ [] ∧ ∀ x ∈ xs, x ≤ limit) ↔
    ((worlds xs).Nonempty ∧ ∀ x ∈ xs, x ≤ limit)
  rw [worlds_nonempty_iff]

theorem fail_gray_iff (limit : Int) (xs : List Int) :
    classify limit xs = .fail ↔
      GrayZone.Core.Guaranteed (worlds xs) (fun a x => ¬good limit a x) () := by
  rw [(classification_spec limit xs).2.2.1, negative_check_iff]
  change (xs ≠ [] ∧ ∀ x ∈ xs, limit < x) ↔
    ((worlds xs).Nonempty ∧ ∀ x ∈ xs, ¬x ≤ limit)
  simp only [worlds_nonempty_iff, not_le]

theorem hold_gray_iff (limit : Int) (xs : List Int) :
    classify limit xs = .hold ↔ (worlds xs).Nonempty ∧
      ¬GrayZone.Core.Guaranteed (worlds xs) (good limit) () ∧
      ¬GrayZone.Core.Guaranteed (worlds xs) (fun a x => ¬good limit a x) () := by
  rw [← pass_gray_iff, ← fail_gray_iff, (classification_spec limit xs).2.1,
      (classification_spec limit xs).2.2.1, worlds_nonempty_iff,
      (classification_spec limit xs).2.2.2]

-- The two necessary witnesses characterize HOLD; no averaging or probability.
theorem hold_witnesses_iff (limit : Int) (xs : List Int) :
    classify limit xs = .hold ↔
      (∃ x ∈ xs, x ≤ limit) ∧ (∃ x ∈ xs, limit < x) := by
  classical
  simp only [(classification_spec limit xs).2.2.2, ne_eq]
  rw [negative_check_iff, CoffeeBenchAssurance.raw_certification_iff]
  constructor
  · rintro ⟨hne, hp, hn⟩
    constructor
    · by_contra h
      apply hn
      refine ⟨hne, fun x hx => ?_⟩
      by_contra hlt
      exact h ⟨x, hx, by omega⟩
    · by_contra h
      apply hp
      refine ⟨hne, fun x hx => ?_⟩
      by_contra hle
      exact h ⟨x, hx, by omega⟩
  · rintro ⟨⟨x, hx, hgood⟩, ⟨y, hy, hbad⟩⟩
    refine ⟨?_, ?_, ?_⟩
    · intro he
      subst xs
      simp at hx
    · rintro ⟨_, hall⟩
      have h := hall y hy
      omega
    · rintro ⟨_, hall⟩
      have h := hall x hx
      omega

-- An explicit adequacy premise connects the finite numerical model to an
-- arbitrary compatible-world set. Duplicate totals do not matter here.
theorem projection_nonempty_iff {W : Type*} (ws : Set W) (load : W → Int)
    (xs : List Int) (cover : ∀ x, x ∈ xs ↔ ∃ w ∈ ws, load w = x) :
    (worlds xs).Nonempty ↔ ws.Nonempty := by
  constructor
  · rintro ⟨x, hx⟩
    have hm : x ∈ xs := hx
    rcases (cover x).mp hm with ⟨w, hw, _⟩
    exact ⟨w, hw⟩
  · rintro ⟨w, hw⟩
    exact ⟨load w, (cover (load w)).mpr ⟨w, hw, rfl⟩⟩

theorem guaranteed_projection_iff {W : Type*} (ws : Set W) (load : W → Int)
    (xs : List Int) (cover : ∀ x, x ∈ xs ↔ ∃ w ∈ ws, load w = x)
    (pred : Int → Prop) :
    GrayZone.Core.Guaranteed (worlds xs) (fun (_ : Unit) x => pred x) () ↔
    GrayZone.Core.Guaranteed ws (fun (_ : Unit) w => pred (load w)) () := by
  constructor
  · intro h
    refine ⟨(projection_nonempty_iff ws load xs cover).mp h.1, ?_⟩
    intro w hw
    exact h.2 (load w) ((cover (load w)).mpr ⟨w, hw, rfl⟩)
  · intro h
    refine ⟨(projection_nonempty_iff ws load xs cover).mpr h.1, ?_⟩
    intro x hx
    have hm : x ∈ xs := hx
    rcases (cover x).mp hm with ⟨w, hw, heq⟩
    have hv : pred (load w) := h.2 w hw
    simpa only [heq] using hv

-- The actual Gray-Zone summary, specialized to one threshold action, is sufficient.
theorem gray_summary_preserves_class (limit : Int) (xs ys : List Int)
    (h : GrayZone.Core.SameSummary (worlds xs) (worlds ys) (good limit)) :
    classify limit xs = classify limit ys := by
  have hi : (classify limit xs = .inconsistent) ↔ (classify limit ys = .inconsistent) := by
    rw [inconsistent_gray_iff, inconsistent_gray_iff, h.1]
  have hp : (classify limit xs = .pass) ↔ (classify limit ys = .pass) :=
    (pass_gray_iff limit xs).trans ((h.2 ()).1.trans (pass_gray_iff limit ys).symm)
  have hf : (classify limit xs = .fail) ↔ (classify limit ys = .fail) :=
    (fail_gray_iff limit xs).trans ((h.2 ()).2.trans (fail_gray_iff limit ys).symm)
  have hh : (classify limit xs = .hold) ↔ (classify limit ys = .hold) := by
    rw [hold_gray_iff, hold_gray_iff, h.1, (h.2 ()).1, (h.2 ()).2]
  cases hv : classify limit xs with
  | pass => exact (hp.mp hv).symm
  | fail => exact (hf.mp hv).symm
  | hold => exact (hh.mp hv).symm
  | inconsistent => exact (hi.mp hv).symm

-- Two max certificates suffice: original load and sign-reversed load. No raw
-- enumeration is required at the recipient IF both certificates are exact.
def negateBuckets {K M : Type} (b : Buckets K M) : Buckets K M :=
  fun k m => negTotals (b k m)

private theorem neg_shift (x : Int) (ys : List Int) :
    (negTotals ys).map (fun y => -x + y) = negTotals (ys.map (fun y => x + y)) := by
  induction ys with
  | nil => rfl
  | cons y ys ih =>
    change (-x + -y) :: (negTotals ys).map (fun y => -x + y) =
      (-(x + y)) :: negTotals (ys.map (fun y => x + y))
    have h : -x + -y = -(x + y) := by omega
    rw [ih, h]

private theorem neg_append (xs ys : List Int) :
    negTotals (xs ++ ys) = negTotals xs ++ negTotals ys := by
  simp only [negTotals, List.map_append]

private theorem pairLoads_neg (xs ys : List Int) :
    pairLoads (negTotals xs) (negTotals ys) = negTotals (pairLoads xs ys) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    change (negTotals ys).map (fun y => -x + y) ++ pairLoads (negTotals xs) (negTotals ys) =
      negTotals (ys.map (fun y => x + y) ++ pairLoads xs ys)
    rw [neg_shift, ih, neg_append]

private theorem bucket_neg {K M : Type} (b : Buckets K M) (k : K) (active : List M) :
    active.flatMap (negateBuckets b k) = negTotals (active.flatMap (b k)) := by
  induction active with
  | nil => rfl
  | cons m rest ih =>
    change negTotals (b k m) ++ rest.flatMap (negateBuckets b k) =
      negTotals (b k m ++ rest.flatMap (b k))
    rw [ih, neg_append]

theorem rawTotals_neg {K M : Type} (left right : Buckets K M)
    (selected : List K) (active : List M) :
    rawTotals (negateBuckets left) (negateBuckets right) selected active =
      negTotals (rawTotals left right selected active) := by
  induction selected with
  | nil => rfl
  | cons k rest ih =>
    change pairLoads (active.flatMap (negateBuckets left k))
        (active.flatMap (negateBuckets right k)) ++
        rawTotals (negateBuckets left) (negateBuckets right) rest active =
      negTotals (pairLoads (active.flatMap (left k)) (active.flatMap (right k)) ++
        rawTotals left right rest active)
    rw [bucket_neg left k active, bucket_neg right k active, pairLoads_neg, ih, neg_append]

def classFromCertificates {K M : Type} (leftHi rightHi leftNeg rightNeg : Certificate K M)
    (selected : List K) (active : List M) (limit : Int) : Verdict :=
  fromChecks
    (upperVerdict limit (certificateUpper leftHi rightHi selected active))
    (upperVerdict (-limit - 1) (certificateUpper leftNeg rightNeg selected active))

def certificateClass {K M : Type} (left right : Buckets K M)
    (selected : List K) (active : List M) (limit : Int) : Verdict :=
  classFromCertificates (summarize left) (summarize right)
    (summarize (negateBuckets left)) (summarize (negateBuckets right)) selected active limit

theorem certificate_class_exact {K M : Type} (left right : Buckets K M)
    (selected : List K) (active : List M) (limit : Int) :
    certificateClass left right selected active limit =
      classify limit (rawTotals left right selected active) := by
  unfold certificateClass classFromCertificates classify
  rw [certified_verdict_exact left right selected active limit,
      certified_verdict_exact (negateBuckets left) (negateBuckets right) selected active (-limit - 1),
      rawTotals_neg]

-- Authority and model availability are current independent Boolean inputs.
def permit (v : Verdict) (available authorized : Bool) : Bool :=
  decide (v = .pass) && available && authorized

theorem permission_iff (v : Verdict) (available authorized : Bool) :
    permit v available authorized = true ↔
      v = .pass ∧ available = true ∧ authorized = true := by
  cases v <;> cases available <;> cases authorized <;> decide

theorem legacy_projection (limit : Int) (xs : List Int) (available authorized : Bool) :
    permit (classify limit xs) available authorized =
      (decide (rawVerdict limit xs = some true) && available && authorized) := by
  have h := (classification_spec limit xs).2.1
  by_cases hp : rawVerdict limit xs = some true
  · simp [permit, hp, h.mpr hp]
  · have hv : classify limit xs ≠ .pass := fun hv => hp (h.mp hv)
    simp [permit, hp, hv]

def profileVerdict (p : CoffeeBenchAssurance.Profile) (selected : List CoffeeBenchAssurance.Key)
    (withdrawn : Bool) (limit : Int) : Verdict :=
  certificateClass Example.leftRows (Example.rightRows p) selected
    (CoffeeBenchAssurance.activeMasks withdrawn) limit

theorem profile_permission_exact (p : CoffeeBenchAssurance.Profile)
    (selected : List CoffeeBenchAssurance.Key) (withdrawn : Bool) (limit : Int)
    (available authorized : Bool) :
    permit (profileVerdict p selected withdrawn limit) available authorized =
      CoffeeBenchAssurance.permission p selected withdrawn limit available authorized := by
  unfold profileVerdict CoffeeBenchAssurance.permission CoffeeBenchAssurance.numericalVerdict
    CoffeeBenchAssurance.upper
  rw [certificate_class_exact, legacy_projection, certified_verdict_exact]

-- Counterexamples: a maximum alone cannot distinguish all-fail from mixed.
theorem upper_collision : maximum [4] = maximum [0, 4] ∧
    classify 3 [4] = .fail ∧ classify 3 [0, 4] = .hold := by decide

theorem no_upper_decoder : ¬∃ decode : Option Int → Verdict,
    ∀ xs, decode (maximum xs) = classify 3 xs := by
  rintro ⟨decode, correct⟩
  have h := (correct [4]).symm.trans
    ((congrArg decode upper_collision.1).trans (correct [0, 4]))
  rw [upper_collision.2.1, upper_collision.2.2] at h
  cases h

theorem binary_collision :
    permit (classify 3 []) true true = false ∧
    permit (classify 3 [4]) true true = false ∧
    permit (classify 3 [0, 4]) true true = false ∧
    classify 3 [] = .inconsistent ∧ classify 3 [4] = .fail ∧
    classify 3 [0, 4] = .hold := by decide

theorem no_binary_decoder : ¬∃ decode : Bool → Verdict,
    ∀ xs, decode (permit (classify 3 xs) true true) = classify 3 xs := by
  rintro ⟨decode, correct⟩
  have h := (correct []).symm.trans
    ((congrArg decode (binary_collision.1.trans binary_collision.2.1.symm)).trans (correct [4]))
  have hn : classify 3 [] ≠ classify 3 [4] := by decide
  exact hn h

-- Four existing receipt projections (not new episodes).
def profileTotals (p : CoffeeBenchAssurance.Profile) (withdrawn : Bool) : List Int :=
  rawTotals Example.leftRows (Example.rightRows p) Example.keys
    (CoffeeBenchAssurance.activeMasks withdrawn)

theorem record_0 : profileTotals 3 false = [2, 0] ∧
    profileVerdict 3 Example.keys false 3 = .pass ∧
    permit (profileVerdict 3 Example.keys false 3) true true = true := by decide

theorem record_1 : profileTotals 3 true = [0, 4, 2, 0] ∧
    profileVerdict 3 Example.keys true 3 = .hold ∧
    permit (profileVerdict 3 Example.keys true 3) true true = false := by decide

theorem record_2 : profileTotals 1 false = [2, 0] ∧
    profileVerdict 1 Example.keys false 3 = .pass ∧
    permit (profileVerdict 1 Example.keys false 3) true true = true := by decide

theorem record_3 : profileTotals 1 true = [2, 2, 2, 0] ∧
    profileVerdict 1 Example.keys true 3 = .pass ∧
    permit (profileVerdict 1 Example.keys true 3) true true = true := by decide

-- Synthetic adversarial fixtures, distinct from historical observations.
theorem boundary_and_gates : classify 3 [3] = .pass ∧ classify 3 [4] = .fail ∧
    profileVerdict 1 Example.keys true (-1) = .fail ∧
    profileVerdict 1 [] true 3 = .inconsistent ∧
    permit (profileVerdict 1 Example.keys true 3) true false = false ∧
    permit (profileVerdict 1 Example.keys true 3) false true = false := by decide

-- The review obligation is a separate state; exact scope/generation and an
-- authorized closure must be supplied. Recovering numerical PASS is not closure.
theorem recovered_permission_preserves_pending_review {Scope : Type}
    {old : GrayZone.Core.ScopeKey Scope → Prop} {event : GrayZone.Core.ReviewEvent Scope}
    {key : GrayZone.Core.ScopeKey Scope}
    (link : event.permit key ↔ permit .pass true true = true)
    (pending : old key) (noClose : ¬GrayZone.Core.AuthorizedClose event key) :
    GrayZone.Core.nextDuties old event key ∧ event.permit key :=
  GrayZone.Core.recovered_permit_does_not_close (link.mpr rfl) pending noClose

theorem denied_reliance_opens_review {Scope : Type}
    {old : GrayZone.Core.ScopeKey Scope → Prop} {event : GrayZone.Core.ReviewEvent Scope}
    {key : GrayZone.Core.ScopeKey Scope} (v : Verdict)
    (link : event.permit key ↔ permit v true false = true) (relied : event.relied key) :
    GrayZone.Core.nextDuties old event key := by
  apply GrayZone.Core.lost_permit_opens_review relied
  intro hp
  have h := (permission_iff v true false).mp (link.mp hp)
  cases h.2.2

theorem native_duty_separate : CoffeeBenchAssurance.remainingKg CoffeeBenchAssurance.nativeShipment = 3 := by decide

end CoffeeGrayBridge
