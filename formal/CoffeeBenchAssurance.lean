import ResponsibilityOS.ResponsibilityHandoff
import AssuranceEconomics

/-!
# CoffeeBench assurance: a domain bridge

This file was added AFTER the sealed implementation experiment. It was not an
asset supplied to either timed worker. It proves properties of the explicit
finite contract below, not a refinement theorem for Python, CoffeeBench's whole
economy, a legal-compliance result, or a monetary advantage of one implementation.

The Handoff import is the pinned 7c3f08d5 ResponsibilityOS graph. The older
ResponsibilityOS dependency of BeaconFiniteClosure is built in a SEPARATE graph.
`verify.py` extracts the recorded native transaction and all four withdrawal
replays, then generates kernel-checked equalities against these definitions.

Loads are declared supplemental assurance units, not native CoffeeBench cash or
inventory. All active left/right rows at a shared key are compatible. The source
status, authorization, payment receipt and effect observation are inputs whose
authenticity and policy justification must be established outside this model.
-/

namespace CoffeeBenchAssurance

open ResponsibilityOS.Handoff

/-! ## Finite evidence: certification requires a nonempty possibility set. -/

theorem raw_certification_iff (limit : Int) (xs : List Int) :
    rawVerdict limit xs = some true ↔ xs ≠ [] ∧ ∀ x ∈ xs, x ≤ limit := by
  cases xs with
  | nil => simp [rawVerdict]
  | cons x xs => simp [rawVerdict, List.all_eq_true]

/-- Exact certificates retain every allowed action under the declared finite
product semantics. Authorization is applied equally and separately on each side. -/
theorem certificate_preserves_legitimate_choice {K M : Type}
    (left right : Buckets K M) (selected : List K) (active : List M)
    (limit : Int) (authorized : Prop) :
    (upperVerdict limit
        (certificateUpper (summarize left) (summarize right) selected active) =
        some true ∧ authorized) ↔
    (rawTotals left right selected active ≠ [] ∧
      (∀ x ∈ rawTotals left right selected active, x ≤ limit) ∧ authorized) := by
  rw [certified_verdict_exact, raw_certification_iff]
  exact and_assoc

theorem empty_case_set_never_certifies {K M : Type}
    (left right : Buckets K M) (selected : List K) (active : List M)
    (limit : Int) (h : rawTotals left right selected active = []) :
    upperVerdict limit
      (certificateUpper (summarize left) (summarize right) selected active) = none := by
  rw [certified_verdict_exact, h]
  rfl

/-! ## Current rows can lose exactly the information needed after withdrawal. -/

abbrev Profile := Example.Profile
abbrev Key := Example.Key

def activeMasks (withdrawn : Bool) : List Bool :=
  if withdrawn then Example.afterWithdrawal else Example.beforeWithdrawal

def upper (p : Profile) (selected : List Key) (withdrawn : Bool) : Option Int :=
  certificateUpper (summarize Example.leftRows) (summarize (Example.rightRows p))
    selected (activeMasks withdrawn)

def numericalVerdict (p : Profile) (selected : List Key)
    (withdrawn : Bool) (limit : Int) : Option Bool :=
  upperVerdict limit (upper p selected withdrawn)

/-- Model availability and recipient checks are not cached with numerical work.
Withdrawal of an exclusion premise expands the numeric possibility set; it
does not by itself forbid every legitimate action. -/
def permission (p : Profile) (selected : List Key) (withdrawn : Bool)
    (limit : Int) (modelAvailable authorized : Bool) : Bool :=
  decide (numericalVerdict p selected withdrawn limit = some true) &&
    modelAvailable && authorized

/-- Two compatible provenance models have the same complete current joined rows,
yet one must be held and the other may proceed after the same withdrawal. -/
theorem withdrawal_separates_permissions :
    Example.currentRows 3 = Example.currentRows 1 ∧
    permission 3 Example.keys true 3 true true = false ∧
    permission 1 Example.keys true 3 true true = true := by decide

/-- This is an information-retention impossibility for the ablation. A
conventional recipient that retains provenance is not subject to this premise. -/
theorem no_current_rows_permission_decoder :
    ¬ ∃ decode : List (Key × Int × Int) → Bool,
      ∀ p, decode (Example.currentRows p) =
        permission p Example.keys true 3 true true := by
  rintro ⟨decode, exactAt⟩
  have collision := (exactAt 3).symm.trans
    ((congrArg decode withdrawal_separates_permissions.1).trans (exactAt 1))
  rw [withdrawal_separates_permissions.2.1,
      withdrawal_separates_permissions.2.2] at collision
  cases collision

/-- In this contract withdrawal can remove a former PASS, so an old Boolean
verdict is insufficient as a cache value. -/
theorem withdrawal_invalidates_old_verdict :
    numericalVerdict 3 Example.keys false 3 = some true ∧
    numericalVerdict 3 Example.keys true 3 = some false := by decide

/-- Explicit non-vacuity: the release admits a legitimate post-withdrawal case. -/
theorem legitimate_case_remains_allowed :
    upper 1 Example.keys true = some 2 ∧
    permission 1 Example.keys true 3 true true = true := by decide

/-- A shared numerical cache never grants authority to a revoked recipient. -/
theorem revoked_recipient_never_allowed (p : Profile) (selected : List Key)
    (withdrawn : Bool) (limit : Int) (modelAvailable : Bool) :
    permission p selected withdrawn limit modelAvailable false = false := by
  simp [permission]

theorem unavailable_model_never_allowed (p : Profile) (selected : List Key)
    (withdrawn : Bool) (limit : Int) (authorized : Bool) :
    permission p selected withdrawn limit false authorized = false := by
  simp [permission]

/-- Cached bounds must still be compared to the current threshold. -/
theorem same_bound_different_policy :
    numericalVerdict 1 Example.keys true 3 = some true ∧
    numericalVerdict 1 Example.keys true 1 = some false := by decide

structure RecipientRequest where
  profile : Profile
  selected : List Key
  withdrawn : Bool
  limit : Int
  modelAvailable : Bool
  authorized : Bool
  recipient : Nat
  unrelatedRevision : Nat

def requestUpper (q : RecipientRequest) : Option Int :=
  upper q.profile q.selected q.withdrawn

def requestPermission (q : RecipientRequest) : Bool :=
  permission q.profile q.selected q.withdrawn q.limit q.modelAvailable q.authorized

/-- Independence is proved only for fields absent from the declared numeric
dependency set. This does not allow reuse across a changed model or withdrawal. -/
theorem unrelated_update_preserves_numerical_work (q : RecipientRequest)
    (recipient revision : Nat) (authorized : Bool) :
    requestUpper { q with recipient := recipient, unrelatedRevision := revision, authorized := authorized } =
      requestUpper q := rfl

theorem reused_bound_still_respects_revocation (q : RecipientRequest) :
    requestUpper { q with authorized := false } = requestUpper q ∧
      requestPermission { q with authorized := false } = false := by
  exact ⟨rfl, revoked_recipient_never_allowed _ _ _ _ _⟩

/-! ## Native order, independent payment effect, and continuing responsibility. -/

structure Shipment where
  order : Nat
  owner : Nat
  orderedKg : Nat
  deliveredKg : Nat
  priceCentsPerKg : Nat
  paidCents : Nat
  initialCashCents : Nat
  observedCashCents : Nat
  deriving DecidableEq, Repr

def remainingKg (s : Shipment) : Nat := s.orderedKg - s.deliveredKg

def nativeShipment : Shipment := ⟨0, 0, 10, 7, 800, 5600, 10000, 4400⟩

/-- Positive remaining quantity is source-indexed at the original order. A
payment is a separate event and is not a shipment discharge record. -/
def shipmentLedger (s : Shipment) :
    AssuranceEconomics.Responsibility.Ledger Unit Nat Nat Nat :=
  { anchor := s.order
    sourceOrigin := fun _ => s.order
    owner := fun _ => s.owner
    pending := fun _ => s.deliveredKg < s.orderedKg }

theorem quantity_conservation (s : Shipment) (h : s.deliveredKg ≤ s.orderedKg) :
    s.deliveredKg + remainingKg s = s.orderedKg := by
  unfold remainingKg
  omega

/-- The native receipt plus the independent ledger read verifies a payment
effect, while the original accepted order retains three undelivered kilograms. -/
theorem native_payment_and_remaining_duty :
    nativeShipment.paidCents =
      nativeShipment.deliveredKg * nativeShipment.priceCentsPerKg ∧
    nativeShipment.observedCashCents + nativeShipment.paidCents =
      nativeShipment.initialCashCents ∧
    remainingKg nativeShipment = 3 ∧
    (shipmentLedger nativeShipment).pending () := by
  simp [nativeShipment, remainingKg, shipmentLedger]

theorem finalization_iff_all_gates_and_delivery (s : Shipment)
    (numericPass authorized executed effectConfirmed : Prop) :
    AssuranceEconomics.Responsibility.Finalized (shipmentLedger s)
      numericPass authorized executed effectConfirmed ↔
    numericPass ∧ authorized ∧ executed ∧ effectConfirmed ∧
      s.orderedKg ≤ s.deliveredKg := by
  simp [AssuranceEconomics.Responsibility.Finalized, shipmentLedger, Nat.not_lt]

/-- Recovery and ownership transfer preserve a pending original-order duty even
when all four other gates are true. This is stronger than checking the sample. -/
theorem payment_review_transfer_cannot_erase_short_delivery (s : Shipment)
    (short : s.deliveredKg < s.orderedKg)
    (newDuty : Unit → Prop) (newOwner : Unit → Nat) :
    ¬ AssuranceEconomics.Responsibility.Finalized
      (AssuranceEconomics.Responsibility.transfer
        (AssuranceEconomics.Responsibility.review (shipmentLedger s) newDuty) newOwner)
      True True True True :=
  AssuranceEconomics.Responsibility.recovery_and_transfer_do_not_finalize
    (shipmentLedger s) newDuty newOwner () short

theorem native_payment_does_not_finalize (newDuty : Unit → Prop)
    (newOwner : Unit → Nat) :
    ¬ AssuranceEconomics.Responsibility.Finalized
      (AssuranceEconomics.Responsibility.transfer
        (AssuranceEconomics.Responsibility.review
          (shipmentLedger nativeShipment) newDuty) newOwner)
      True True True True :=
  payment_review_transfer_cannot_erase_short_delivery nativeShipment (by decide)
    newDuty newOwner

/-- Even a completed shipment cannot be finalized from permission alone. -/
theorem permission_alone_is_not_effect_confirmation (s : Shipment) :
    ¬ AssuranceEconomics.Responsibility.Finalized (shipmentLedger s)
      True True True False := by
  intro h
  exact h.2.2.2.1

/-- Non-vacuity of the completion rule: a fully delivered, independently checked
case can finalize. This is a declared positive fixture, not an observed new trade. -/
theorem complete_delivery_can_finalize :
    AssuranceEconomics.Responsibility.Finalized
      (shipmentLedger { nativeShipment with deliveredKg := 10 }) True True True True := by
  simp [AssuranceEconomics.Responsibility.Finalized, shipmentLedger, nativeShipment]

/-! ## Exact conditional reuse economics, with a symmetric conventional baseline. -/

/-- Parametric cost threshold, not a fitted observation or implementation speed
theorem. All monetary/labor valuations must be supplied by a separate study. -/
theorem reuse_break_even (setup perReuse perRebuild uses : Int) :
    setup + uses * perReuse < uses * perRebuild ↔
      setup < uses * (perRebuild - perReuse) := by
  rw [Int.mul_sub]
  omega

inductive Plan where
  | rebuild
  | reuse
  deriving DecidableEq, Repr

def planCost (setup perReuse perRebuild uses : Nat) : Plan → Nat
  | .rebuild => perRebuild * uses
  | .reuse => setup + perReuse * uses

def availablePlans : List Plan := [.rebuild, .reuse]

/-- Giving both implementations the same feasible reuse capability and cost
model gives the same optimum. The theorem grants no exclusive advantage to D. -/
theorem shared_capabilities_have_equal_optimum
    (setup perReuse perRebuild uses : Nat) :
    AssuranceEconomics.Economics.minimum
      (availablePlans.map (planCost setup perReuse perRebuild uses)) =
    AssuranceEconomics.Economics.minimum
      (availablePlans.reverse.map (planCost setup perReuse perRebuild uses)) := by
  apply AssuranceEconomics.Economics.same_capabilities_same_optimum
    availablePlans availablePlans.reverse (planCost setup perReuse perRebuild uses)
    (planCost setup perReuse perRebuild uses)
  · decide
  · decide
  · intro p hp
    exact ⟨p, List.mem_reverse.mpr hp, Nat.le_refl _⟩
  · intro p hp
    exact ⟨p, List.mem_reverse.mp hp, Nat.le_refl _⟩

/-- A checked illustration of the upstream declared cost recipe. These are
synthetic units, not elapsed seconds, token prices, or a measured financial ROI. -/
theorem synthetic_reuse_threshold (uses : Nat) :
    planCost 16 3 12 uses .reuse < planCost 16 3 12 uses .rebuild ↔ 2 ≤ uses :=
  AssuranceEconomics.Economics.reuse_strict_break_even uses

end CoffeeBenchAssurance
