#  Intestate Calculator – Philippine Civil Code (Arts 960‑1014)
#  Implements the classic "25 rules" table.
#  Uses **Pydantic v2** for input validation.

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
from typing import List, Dict, Optional, Tuple

from pydantic import BaseModel, Field, ValidationError

#  ─────────────────────────────────────────────────────────────────────────────
#  MODEL DEFINITIONS
#  ─────────────────────────────────────────────────────────────────────────────


class Relation(Enum):
    LEGITIMATE_CHILD = "legitimate_child"
    ILLEGITIMATE_CHILD = "illegitimate_child"
    ASCENDANT = "ascendant"  # parent / grand‑parent lines
    ILLEGITIMATE_PARENT = "illegitimate_parent"  # illegitimate parents specifically
    SPOUSE = "spouse"
    COLLATERAL = "collateral"  # siblings ‑ cousins ≤ 5th degree
    ILLEGITIMATE_SIBLING = "illegitimate_sibling"  # illegitimate siblings specifically


class BloodType(Enum):
    FULL = "full"  # same father & mother (for siblings)
    HALF = "half"  # only one common parent
    NA = "na"  # not applicable (children, spouse, etc.)


class Heir(BaseModel):
    name: str = Field(..., description="Heir's display name")
    relation: Relation
    # For collaterals we need degree (siblings = 2, nephews/nieces = 3, etc.)
    # For ascendants we need degree (parents = 1, grandparents = 2, etc.)
    degree: Optional[int] = None
    blood: BloodType = BloodType.NA
    # mark if this heir is disqualified (predeceased, incapacitated, disinherited, etc.)
    disqualified: bool = False
    disqualification_reason: Optional[str] = None
    # descendants who may represent this heir; recursion supported
    descendants: List["Heir"] = Field(default_factory=list)

    # validation helpers ------------------------------------------------------
    @classmethod
    def sibling(cls, name: str, full_blood: bool = True, illegitimate: bool = False):
        relation = "illegitimate_sibling" if illegitimate else "collateral"
        return cls(
            name=name,
            relation=relation,
            degree=2,
            blood="full" if full_blood else "half",
        )

    @classmethod
    def parent(cls, name: str, illegitimate: bool = False):
        relation = "illegitimate_parent" if illegitimate else "ascendant"
        return cls(
            name=name,
            relation=relation,
            degree=1,
            blood="na",
        )

    @classmethod
    def grandparent(cls, name: str):
        return cls(
            name=name,
            relation="ascendant",
            degree=2,
            blood="na",
        )

    class Config:
        use_enum_values = True


class SuccessionCombination(BaseModel):
    """Represents one of the 25 succession combinations"""

    number: int
    description: str
    applicable_articles: str
    distribution_rule: str


# Define the 25 succession combinations
SUCCESSION_COMBINATIONS = [
    SuccessionCombination(
        number=1,
        description="legitimate children alone",
        applicable_articles="979",
        distribution_rule="the whole estate, divided equally",
    ),
    SuccessionCombination(
        number=2,
        description="legitimate children & illegitimate children",
        applicable_articles="983 & 176 (FC)",
        distribution_rule="the whole estate, each illegitimate child getting 1/2 the share of one legitimate child",
    ),
    SuccessionCombination(
        number=3,
        description="legitimate children & surviving spouse",
        applicable_articles="996",
        distribution_rule="the whole estate, divided equally (the surviving spouse counted as one legitimate child)",
    ),
    SuccessionCombination(
        number=4,
        description="legitimate children, surviving spouse & illegitimate children",
        applicable_articles="999 & 176 (FC)",
        distribution_rule="the whole estate, the surviving spouse being counted as one legitimate child and each illegitimate child getting 1/2 the share of one legitimate child",
    ),
    SuccessionCombination(
        number=5,
        description="legitimate parents alone",
        applicable_articles="985",
        distribution_rule="the whole estate, divided equally",
    ),
    SuccessionCombination(
        number=6,
        description="legitimate ascendants (other than parents) alone",
        applicable_articles="987",
        distribution_rule="the whole estate, observing, in proper cases, the rule of division by line",
    ),
    SuccessionCombination(
        number=7,
        description="legitimate parents & illegitimate children",
        applicable_articles="991",
        distribution_rule="legitimate parents—1/2 of the estate; illegitimate children—1/2 of the estate",
    ),
    SuccessionCombination(
        number=8,
        description="legitimate parents & surviving spouse",
        applicable_articles="997",
        distribution_rule="legitimate parents—1/2 of the estate; surviving spouse—1/2 of the estate",
    ),
    SuccessionCombination(
        number=9,
        description="legitimate parents, surviving spouse, illegitimate children",
        applicable_articles="1000",
        distribution_rule="legitimate parents—1/2 of the estate; surviving spouse—1/4 of the estate; illegitimate children—1/4 of the estate",
    ),
    SuccessionCombination(
        number=10,
        description="illegitimate children alone",
        applicable_articles="988",
        distribution_rule="the whole estate, divided equally",
    ),
    SuccessionCombination(
        number=11,
        description="illegitimate children & surviving spouse",
        applicable_articles="998",
        distribution_rule="illegitimate children—1/2 of the estate; surviving spouse—1/2 of the estate",
    ),
    SuccessionCombination(
        number=12,
        description="surviving spouse alone",
        applicable_articles="994 & 995",
        distribution_rule="the whole estate",
    ),
    SuccessionCombination(
        number=13,
        description="surviving spouse & illegitimate parents",
        applicable_articles="no article governing (by analogy with Art. 997 & Art. 977)",
        distribution_rule="surviving spouse—1/2 of the estate; illegitimate parents—1/2 of the estate",
    ),
    SuccessionCombination(
        number=14,
        description="surviving spouse & legitimate brothers & sisters, nephews & nieces",
        applicable_articles="1001",
        distribution_rule="surviving spouse—1/2 of the estate; legitimate brothers, sisters, nephews, nieces—1/2 of the estate (the nephews and nieces inheriting by representation, in the proper cases)",
    ),
    SuccessionCombination(
        number=15,
        description="surviving spouse & illegitimate brothers & sisters, nephews & nieces",
        applicable_articles="994",
        distribution_rule="surviving spouse—1/2 of the estate; illegitimate brothers, sisters, nephews, nieces—1/2 of the estate (the nephews and nieces inheriting by representation, in the proper cases)",
    ),
    SuccessionCombination(
        number=16,
        description="illegitimate parents alone",
        applicable_articles="993",
        distribution_rule="the whole estate",
    ),
    SuccessionCombination(
        number=17,
        description="illegitimate parents & children of any kind",
        applicable_articles="cf. 993",
        distribution_rule="illegitimate parents—excluded; children—inherit in accordance with Nos. 1, 2, & 10, supra",
    ),
    SuccessionCombination(
        number=18,
        description="legitimate brothers & sisters alone",
        applicable_articles="1004 & 1006",
        distribution_rule="the whole estate, with a brother/sister of the half-blood inheriting 1/2 the share of a brother/sister of the full-blood",
    ),
    SuccessionCombination(
        number=19,
        description="legitimate brothers & sisters, nephews & nieces",
        applicable_articles="1005 & 1008",
        distribution_rule="the whole estate, observing the 2:1 proportion of full- and half-blood fraternity and the nephews and nieces inheriting by representation in the proper cases",
    ),
    SuccessionCombination(
        number=20,
        description="nephews & nieces with uncles & aunts",
        applicable_articles="1009 by inference",
        distribution_rule="uncles and aunts—excluded; nephews and nieces inheriting in accordance with No. 23, infra",
    ),
    SuccessionCombination(
        number=21,
        description="illegitimate brothers and sisters alone",
        applicable_articles="no article governing (by analogy with No. 18, supra & Art. 977)",
        distribution_rule="the whole estate, observing the 2:1 proportion of full- and half-blood fraternity",
    ),
    SuccessionCombination(
        number=22,
        description="illegitimate brothers, sisters, nephews, and nieces",
        applicable_articles="no article governing (by analogy with No. 19, supra)",
        distribution_rule="the whole estate, as in No. 19, supra, by analogy",
    ),
    SuccessionCombination(
        number=23,
        description="nephews & nieces alone",
        applicable_articles="975 & 1008",
        distribution_rule="the whole estate, per capita, but observing the 2:1 proportion for the full- and the half-blood",
    ),
    SuccessionCombination(
        number=24,
        description="other collaterals",
        applicable_articles="1009 & 1010",
        distribution_rule="the whole estate, per capita, the nearer in degree excluding the more remote",
    ),
    SuccessionCombination(
        number=25,
        description="State",
        applicable_articles="1011",
        distribution_rule="the whole estate",
    ),
]


class SuccessionResult(BaseModel):
    """Result of intestate succession calculation"""

    shares: Dict[str, Decimal]
    applied_combination: SuccessionCombination


#  ─────────────────────────────────────────────────────────────────────────────
#  MAIN CALCULATION ROUTINE
#  ─────────────────────────────────────────────────────────────────────────────


def calculate_intestate_shares(
    net_estate: Decimal, heirs: List[Heir]
) -> Tuple[Dict[str, Decimal], SuccessionCombination]:
    """Return tuple of (shares_dict, applied_combination) applying the 25 rules."""

    # — group heirs -----------------------------------------------------------
    L = [h for h in heirs if h.relation == "legitimate_child"]
    I = [h for h in heirs if h.relation == "illegitimate_child"]

    # Separate parents from other ascendants by degree
    A_parents = [h for h in heirs if h.relation == "ascendant" and h.degree == 1]
    A_other = [
        h for h in heirs if h.relation == "ascendant" and h.degree and h.degree > 1
    ]
    A = A_parents + A_other  # All legitimate ascendants

    IP = [
        h for h in heirs if h.relation == "illegitimate_parent"
    ]  # illegitimate parents
    S = next((h for h in heirs if h.relation == "spouse"), None)

    # Separate legitimate and illegitimate collaterals
    C = [h for h in heirs if h.relation == "collateral"]
    IC = [
        h for h in heirs if h.relation == "illegitimate_sibling"
    ]  # illegitimate siblings

    # All collaterals combined for some logic
    all_collaterals = C + IC

    result: Dict[str, Decimal] = {}
    applied_combination: SuccessionCombination = None

    # helper for rounding to centavos ----------------------------------------
    def peso(value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # ──────────────────────────────────────────────────────────────────
    #  RULES SECTION – order matters, mimic priority in table
    # ──────────────────────────────────────────────────────────────────

    # 1‑4 — legitimate children present --------------------------------------
    if L:
        if I and S:
            # Combination 4: legitimate children, surviving spouse & illegitimate children
            applied_combination = SUCCESSION_COMBINATIONS[3]
        elif I:
            # Combination 2: legitimate children & illegitimate children
            applied_combination = SUCCESSION_COMBINATIONS[1]
        elif S:
            # Combination 3: legitimate children & surviving spouse
            applied_combination = SUCCESSION_COMBINATIONS[2]
        else:
            # Combination 1: legitimate children alone
            applied_combination = SUCCESSION_COMBINATIONS[0]

        # denominator = legit kids + spouse (if any) + ½ per illegitimate child
        divisor = len(L) + (1 if S else 0) + (len(I) * Decimal("0.5"))
        base_share = net_estate / Decimal(divisor)

        # Legitimate children
        for child in L:
            result[child.name] = peso(base_share)

        # Spouse (Art. 996)
        if S:
            result[S.name] = peso(base_share)

        # Illegitimate children (Art. 991)
        for ic in I:
            result[ic.name] = peso(base_share / Decimal(2))

        return result, applied_combination

    # 5‑9 — no legitimate children, consider legitimate ascendants -----------
    if A:
        if I and S:
            # Combination 9: legitimate parents, surviving spouse, illegitimate children
            applied_combination = SUCCESSION_COMBINATIONS[8]
        elif I:
            # Combination 7: legitimate parents & illegitimate children
            applied_combination = SUCCESSION_COMBINATIONS[6]
        elif S:
            # Combination 8: legitimate parents & surviving spouse
            applied_combination = SUCCESSION_COMBINATIONS[7]
        else:
            # Distinguish between parents and other ascendants
            if A_parents and not A_other:
                # Combination 5: legitimate parents alone
                applied_combination = SUCCESSION_COMBINATIONS[4]
            else:
                # Combination 6: legitimate ascendants (other than parents) alone
                applied_combination = SUCCESSION_COMBINATIONS[5]

        asc_pool = net_estate * Decimal("0.50")  # 1) ascendants
        share_asc = asc_pool / len(A)
        for asc in A:
            result[asc.name] = peso(share_asc)

        # 2) remaining half goes to spouse and/or illegitimate children
        remainder = net_estate - asc_pool  # == 50 %
        if I or S:
            divisor = len(I) + (1 if S else 0)  # per-capita
            share_each = remainder / divisor
            if S:
                result[S.name] = peso(share_each)
            for ic in I:
                result[ic.name] = peso(share_each)
        return result, applied_combination

    # 10‑11 — only illegitimate children (maybe spouse) -----------------------
    if I:
        if S:
            # Combination 11: illegitimate children & surviving spouse
            applied_combination = SUCCESSION_COMBINATIONS[10]
            spouse_share = net_estate / Decimal(2)
            result[S.name] = peso(spouse_share)
            child_share = spouse_share / len(I)
        else:
            # Combination 10: illegitimate children alone
            applied_combination = SUCCESSION_COMBINATIONS[9]
            child_share = net_estate / len(I)
        for ic in I:
            result[ic.name] = peso(child_share)
        return result, applied_combination

    # 12 — spouse only --------------------------------------------------------
    if S and not all_collaterals and not IP:
        # Combination 12: surviving spouse alone
        applied_combination = SUCCESSION_COMBINATIONS[11]
        result[S.name] = peso(net_estate)
        return result, applied_combination

    # 13 — surviving spouse & illegitimate parents ---------------------------
    if S and IP:
        # Combination 13: surviving spouse & illegitimate parents
        applied_combination = SUCCESSION_COMBINATIONS[12]
        spouse_half = net_estate / Decimal(2)
        result[S.name] = peso(spouse_half)

        # Illegitimate parents share the other half
        ip_share = spouse_half / len(IP)
        for ip in IP:
            result[ip.name] = peso(ip_share)
        return result, applied_combination

    # 14‑15 — spouse + collaterals -------------------------------------------
    if S and all_collaterals:
        # Determine which combination based on collateral types
        if C and not IC:
            # Combination 14: surviving spouse & legitimate brothers & sisters, nephews & nieces
            applied_combination = SUCCESSION_COMBINATIONS[13]
        elif IC:
            # Combination 15: surviving spouse & illegitimate brothers & sisters, nephews & nieces
            applied_combination = SUCCESSION_COMBINATIONS[14]
        else:
            # Default to 14
            applied_combination = SUCCESSION_COMBINATIONS[13]

        spouse_half = net_estate / Decimal(2)
        result[S.name] = peso(spouse_half)
        coll_balance = net_estate - spouse_half
        coll_result, _ = _distribute_collaterals(coll_balance, all_collaterals)
        result.update(coll_result)
        return result, applied_combination

    # 16 — illegitimate parents alone ----------------------------------------
    if IP and not S and not all_collaterals:
        # Combination 16: illegitimate parents alone
        applied_combination = SUCCESSION_COMBINATIONS[15]
        ip_share = net_estate / len(IP)
        for ip in IP:
            result[ip.name] = peso(ip_share)
        return result, applied_combination

    # 17 — illegitimate parents & children of any kind -----------------------
    # Note: This case is already handled above since children exclude illegitimate parents
    # This combination would only apply if there are illegitimate parents with children,
    # but children take precedence and illegitimate parents are excluded
    # We keep this for completeness but it's handled by the exclusion logic above

    # 18‑24 — collaterals only -----------------------------------------------
    if all_collaterals:
        # Determine which combination based on collateral types and degrees
        if C and not IC:
            # Legitimate collaterals only
            min_degree = min(h.degree for h in C if h.degree is not None)

            # Check for nephews/nieces with uncles/aunts (combination 20)
            has_nephews_nieces = any(h.degree == 3 for h in C)
            has_uncles_aunts = any(h.degree == 2 for h in C)

            if min_degree == 2:  # siblings
                if len(C) == len([h for h in C if h.degree == 2]):
                    # Combination 18: legitimate brothers & sisters alone
                    applied_combination = SUCCESSION_COMBINATIONS[17]
                else:
                    # Combination 19: legitimate brothers & sisters, nephews & nieces
                    applied_combination = SUCCESSION_COMBINATIONS[18]
            elif has_nephews_nieces and has_uncles_aunts:
                # Combination 20: nephews & nieces with uncles & aunts
                # Uncles/aunts are excluded, only nephews/nieces inherit
                applied_combination = SUCCESSION_COMBINATIONS[19]
                nephews_nieces = [h for h in C if h.degree == 3]
                coll_result, _ = _distribute_collaterals(net_estate, nephews_nieces)
                result.update(coll_result)
                return result, applied_combination
            elif min_degree == 3:  # nephews & nieces
                # Combination 23: nephews & nieces alone
                applied_combination = SUCCESSION_COMBINATIONS[22]
            else:
                # Combination 24: other collaterals
                applied_combination = SUCCESSION_COMBINATIONS[23]
        elif IC and not C:
            # Illegitimate collaterals only
            min_degree = min(h.degree for h in IC if h.degree is not None)
            if min_degree == 2:  # illegitimate siblings
                if len(IC) == len([h for h in IC if h.degree == 2]):
                    # Combination 21: illegitimate brothers and sisters alone
                    applied_combination = SUCCESSION_COMBINATIONS[20]
                else:
                    # Combination 22: illegitimate brothers, sisters, nephews, and nieces
                    applied_combination = SUCCESSION_COMBINATIONS[21]
            else:
                # Other illegitimate collaterals
                applied_combination = SUCCESSION_COMBINATIONS[21]
        else:
            # Mixed legitimate and illegitimate collaterals - default to appropriate combination
            applied_combination = SUCCESSION_COMBINATIONS[
                17
            ]  # Default to legitimate siblings

        coll_result, _ = _distribute_collaterals(net_estate, all_collaterals)
        result.update(coll_result)
        return result, applied_combination

    # 25 — escheat ------------------------------------------------------------
    # Combination 25: State
    applied_combination = SUCCESSION_COMBINATIONS[24]
    return {}, applied_combination  # State takes all (Arts 1011‑1014)


#  ─────────────────────────────────────────────────────────────────────────────
#  Collateral distribution helper (siblings ➜ cousins ≤ 5th degree)
#  ─────────────────────────────────────────────────────────────────────────────


def _distribute_collaterals(
    pool: Decimal, collaterals: List[Heir]
) -> Tuple[Dict[str, Decimal], Optional[SuccessionCombination]]:
    """Distribute *pool* among the nearest‑degree collaterals with Art 1006 ratios."""

    if not collaterals:
        return {}, None

    # 1. Determine nearest degree (nearest degree excludes more remote)
    min_deg = min(h.degree for h in collaterals if h.degree is not None)
    same_deg = [h for h in collaterals if h.degree == min_deg]

    # 2. Distinguish full‑blood vs half‑blood if siblings (degree 2)
    # This applies to both legitimate and illegitimate siblings
    if min_deg == 2:
        fulls = [h for h in same_deg if h.blood == "full"]
        halves = [h for h in same_deg if h.blood == "half"]
        if halves:  # Art 1006 weighting 2 : 1 (full blood gets double)
            unit = pool / (Decimal(2 * len(fulls) + len(halves)))
            shares = {}
            for h in fulls:
                shares[h.name] = (unit * 2).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
            for h in halves:
                shares[h.name] = unit.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            return shares, None

    # 3. All same degree, pure per‑capita distribution
    per_head = pool / len(same_deg)
    return {
        h.name: per_head.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        for h in same_deg
    }, None


def calculate_intestate_shares_with_disqualifications(
    net_estate: Decimal, heirs: List[Heir]
) -> Tuple[Dict[str, Decimal], SuccessionCombination]:
    """
    Compute intestate shares with recursive reallocation for disqualified heirs.

    Algorithm:
    - Exclude heirs who are disqualified and have no descendants (their class falls back per legal priority).
    - Keep disqualified heirs that have descendants as placeholders to reserve their branch share.
    - Run the base distribution on the filtered set to get top-level shares and combination.
    - For each disqualified placeholder with descendants, recursively distribute their share among their descendants using this same function.
    - Aggregate results; if a descendant subtree yields no distribution, the placeholder effectively vanishes and the top-level should be recomputed without them.
      To handle this, we re-run once with that placeholder removed and return that result.
    """

    # Partition heirs
    reserved_branches: List[Heir] = [
        h for h in heirs if getattr(h, "disqualified", False) and h.descendants
    ]
    excluded: List[Heir] = [
        h for h in heirs if getattr(h, "disqualified", False) and not h.descendants
    ]
    eligible: List[Heir] = [h for h in heirs if not getattr(h, "disqualified", False)]

    # Heirs participating in initial combination/share: eligible + reserved branches
    base_heirs: List[Heir] = eligible + reserved_branches

    # If everything is excluded, nothing to distribute at this level
    if not base_heirs:
        return {}, SUCCESSION_COMBINATIONS[24]

    base_shares, top_combo = calculate_intestate_shares(net_estate, base_heirs)

    final_shares: Dict[str, Decimal] = {}

    # Flag to detect empty subtree requiring fallback recomputation
    placeholders_without_effective_descendants: List[Heir] = []

    for heir in base_heirs:
        share = base_shares.get(heir.name, Decimal("0"))
        if share == 0:
            continue
        if getattr(heir, "disqualified", False):
            if heir.descendants:
                sub_shares, _ = calculate_intestate_shares_with_disqualifications(
                    share, heir.descendants
                )
                if sub_shares:
                    for n, amt in sub_shares.items():
                        final_shares[n] = final_shares.get(n, Decimal("0")) + amt
                else:
                    # No effective descendants; mark for fallback recomputation
                    placeholders_without_effective_descendants.append(heir)
            # If disqualified with no descendants, they wouldn't be in base_heirs
        else:
            final_shares[heir.name] = final_shares.get(heir.name, Decimal("0")) + share

    # If any reserved branch ended up with no effective descendants, recompute without them
    if placeholders_without_effective_descendants:
        filtered = [
            h for h in base_heirs if h not in placeholders_without_effective_descendants
        ]
        # Re-run from scratch without those placeholders
        return calculate_intestate_shares_with_disqualifications(net_estate, filtered)

    return final_shares, top_combo


#  ─────────────────────────────────────────────────────────────────────────────
#  DEMO (run this file directly)
#  ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from decimal import Decimal

    # Example 1: Mixed family with legitimate children, illegitimate children, and spouse
    print("=== EXAMPLE 1: Mixed Family ===")
    heirs = [
        Heir(name="Ana", relation="legitimate_child"),
        Heir(name="Ben", relation="legitimate_child"),
        Heir(name="Iggy", relation="illegitimate_child"),
        Heir(name="Iris", relation="illegitimate_child"),
        Heir(name="Dana", relation="spouse"),
    ]

    net = Decimal("10000000")
    shares, combination = calculate_intestate_shares(net, heirs)
    print(f"Applied Combination: {combination.number} - {combination.description}")
    print(f"Articles: {combination.applicable_articles}")
    print(f"Rule: {combination.distribution_rule}")
    print("\nShares:")
    for k, v in shares.items():
        print(f"{k:<15} : ₱{v:,.2f}")

    # Example 2: Legitimate ascendants (other than parents) - Combination 6
    print("\n=== EXAMPLE 2: Legitimate Ascendants (Other Than Parents) ===")
    heirs2 = [
        Heir.grandparent("Paternal Grandfather"),
        Heir.grandparent("Maternal Grandmother"),
    ]

    shares2, combination2 = calculate_intestate_shares(net, heirs2)
    print(f"Applied Combination: {combination2.number} - {combination2.description}")
    print(f"Articles: {combination2.applicable_articles}")
    print(f"Rule: {combination2.distribution_rule}")
    print("\nShares:")
    for k, v in shares2.items():
        print(f"{k:<25} : ₱{v:,.2f}")

    # Example 3: Illegitimate siblings alone - Combination 21
    print("\n=== EXAMPLE 3: Illegitimate Siblings Alone ===")
    heirs3 = [
        Heir.sibling("Illegitimate Sister", full_blood=True, illegitimate=True),
        Heir.sibling("Illegitimate Brother", full_blood=False, illegitimate=True),
    ]

    shares3, combination3 = calculate_intestate_shares(net, heirs3)
    print(f"Applied Combination: {combination3.number} - {combination3.description}")
    print(f"Articles: {combination3.applicable_articles}")
    print(f"Rule: {combination3.distribution_rule}")
    print("\nShares:")
    for k, v in shares3.items():
        print(f"{k:<20} : ₱{v:,.2f}")

    # Example 4: Nephews/nieces with uncles/aunts - Combination 20 (uncles/aunts excluded)
    print(
        "\n=== EXAMPLE 4: Nephews/Nieces with Uncles/Aunts (Uncles/Aunts Excluded) ==="
    )
    heirs4 = [
        Heir(
            name="Uncle", relation="collateral", degree=2, blood="full"
        ),  # Should be excluded
        Heir(
            name="Aunt", relation="collateral", degree=2, blood="full"
        ),  # Should be excluded
        Heir(
            name="Nephew", relation="collateral", degree=3, blood="na"
        ),  # Should inherit
        Heir(
            name="Niece", relation="collateral", degree=3, blood="na"
        ),  # Should inherit
    ]

    shares4, combination4 = calculate_intestate_shares(net, heirs4)
    print(f"Applied Combination: {combination4.number} - {combination4.description}")
    print(f"Articles: {combination4.applicable_articles}")
    print(f"Rule: {combination4.distribution_rule}")
    print("\nShares:")
    for k, v in shares4.items():
        print(f"{k:<20} : ₱{v:,.2f}")

    # Example 5: Spouse with illegitimate siblings - Combination 15
    print("\n=== EXAMPLE 5: Spouse with Illegitimate Siblings ===")
    heirs5 = [
        Heir(name="Surviving Spouse", relation="spouse"),
        Heir.sibling("Illegitimate Sister", full_blood=True, illegitimate=True),
        Heir.sibling("Illegitimate Brother", full_blood=False, illegitimate=True),
    ]

    shares5, combination5 = calculate_intestate_shares(net, heirs5)
    print(f"Applied Combination: {combination5.number} - {combination5.description}")
    print(f"Articles: {combination5.applicable_articles}")
    print(f"Rule: {combination5.distribution_rule}")
    print("\nShares:")
    for k, v in shares5.items():
        print(f"{k:<20} : ₱{v:,.2f}")

    # Example 6: Illegitimate parents with spouse - Combination 13
    print("\n=== EXAMPLE 6: Illegitimate Parents with Spouse ===")
    heirs6 = [
        Heir.parent("Illegitimate Father", illegitimate=True),
        Heir.parent("Illegitimate Mother", illegitimate=True),
        Heir(name="Surviving Spouse", relation="spouse"),
    ]

    shares6, combination6 = calculate_intestate_shares(net, heirs6)
    print(f"Applied Combination: {combination6.number} - {combination6.description}")
    print(f"Articles: {combination6.applicable_articles}")
    print(f"Rule: {combination6.distribution_rule}")
    print("\nShares:")
    for k, v in shares6.items():
        print(f"{k:<20} : ₱{v:,.2f}")

    # Example 7: Legitimate parents vs grandparents - Combination 5
    print("\n=== EXAMPLE 7: Legitimate Parents Alone ===")
    heirs7 = [
        Heir.parent("Father"),
        Heir.parent("Mother"),
    ]

    shares7, combination7 = calculate_intestate_shares(net, heirs7)
    print(f"Applied Combination: {combination7.number} - {combination7.description}")
    print(f"Articles: {combination7.applicable_articles}")
    print(f"Rule: {combination7.distribution_rule}")
    print("\nShares:")
    for k, v in shares7.items():
        print(f"{k:<20} : ₱{v:,.2f}")

    # Example 8: Illegitimate parents with children (should exclude illegitimate parents)
    print("\n=== EXAMPLE 8: Illegitimate Parents with Children (Parents Excluded) ===")
    heirs8 = [
        Heir(name="Legitimate Child", relation="legitimate_child"),
        Heir.parent("Illegitimate Father", illegitimate=True),
        Heir.parent("Illegitimate Mother", illegitimate=True),
    ]

    shares8, combination8 = calculate_intestate_shares(net, heirs8)
    print(f"Applied Combination: {combination8.number} - {combination8.description}")
    print(f"Articles: {combination8.applicable_articles}")
    print(f"Rule: {combination8.distribution_rule}")
    print("\nShares:")
    for k, v in shares8.items():
        print(f"{k:<20} : ₱{v:,.2f}")
    if not any("Illegitimate" in k for k in shares8.keys()):
        print(
            "Note: Illegitimate parents are excluded when children are present (Combination 17)"
        )
