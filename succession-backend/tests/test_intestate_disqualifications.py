from decimal import Decimal

from intestate_calculator import (
    Heir,
    calculate_intestate_shares_with_disqualifications,
    SUCCESSION_COMBINATIONS,
)


def assert_amounts_close(a: Decimal, b: Decimal, tol: Decimal = Decimal("0.01")):
    assert abs(a - b) <= tol, f"{a} != {b} within {tol}"


def test_disqualified_legitimate_child_with_descendants_and_spouse():
    # Estate: 1,000,000
    # Heirs: Child A, Child B (disqualified with 2 descendants), Spouse
    net = Decimal("1000000")
    heirs = [
        Heir(name="Child A", relation="legitimate_child"),
        Heir(
            name="Child B",
            relation="legitimate_child",
            disqualified=True,
            descendants=[
                Heir(name="Grandchild B1", relation="legitimate_child"),
                Heir(name="Grandchild B2", relation="legitimate_child"),
            ],
        ),
        Heir(name="Spouse", relation="spouse"),
    ]

    shares, combo = calculate_intestate_shares_with_disqualifications(net, heirs)

    # Expect top-level combination 3: legit children & spouse
    assert combo.number == 3

    # Expected: each legit child + spouse = 1/3; B's 1/3 goes to B1 and B2 equally
    expected = {
        "Child A": Decimal("333333.33"),
        "Spouse": Decimal("333333.33"),
        "Grandchild B1": Decimal("166666.67"),
        "Grandchild B2": Decimal("166666.67"),
    }
    for k, v in expected.items():
        assert_amounts_close(shares[k], v)
    assert_amounts_close(sum(shares.values()), net)


def test_disqualified_legitimate_child_without_descendants():
    net = Decimal("1000000")
    heirs = [
        Heir(name="Child A", relation="legitimate_child"),
        Heir(name="Child B", relation="legitimate_child", disqualified=True),
    ]

    shares, combo = calculate_intestate_shares_with_disqualifications(net, heirs)

    # With B excluded and no spouse, A takes all (combination 1)
    assert combo.number == 1
    assert_amounts_close(shares["Child A"], net)
    assert "Child B" not in shares


def test_nested_disqualifications_two_levels():
    net = Decimal("900000")
    heirs = [
        Heir(name="Child A", relation="legitimate_child"),
        Heir(
            name="Child B",
            relation="legitimate_child",
            disqualified=True,
            descendants=[
                Heir(
                    name="B1",
                    relation="legitimate_child",
                    disqualified=True,
                    descendants=[
                        Heir(name="B1a", relation="legitimate_child"),
                        Heir(name="B1b", relation="legitimate_child"),
                    ],
                ),
            ],
        ),
        Heir(name="Spouse", relation="spouse"),
    ]

    shares, combo = calculate_intestate_shares_with_disqualifications(net, heirs)

    # Top-level: A, B (placeholder), Spouse => thirds of 900,000 => 300,000 each
    # B's 300,000 goes to B1 (placeholder), then to B1a & B1b equally => 150,000 each
    expected = {
        "Child A": Decimal("300000.00"),
        "Spouse": Decimal("300000.00"),
        "B1a": Decimal("150000.00"),
        "B1b": Decimal("150000.00"),
    }
    assert combo.number == 3
    for k, v in expected.items():
        assert_amounts_close(shares[k], v)
    assert_amounts_close(sum(shares.values()), net)


def test_all_disqualified_no_descendants_escheat():
    net = Decimal("500000")
    heirs = [
        Heir(name="Child A", relation="legitimate_child", disqualified=True),
        Heir(name="Child B", relation="legitimate_child", disqualified=True),
    ]

    shares, combo = calculate_intestate_shares_with_disqualifications(net, heirs)

    assert shares == {}
    assert combo.number == 25  # State


def test_spouse_and_legit_siblings_with_one_disqualified_represented_by_nephews():
    net = Decimal("1000000")
    heirs = [
        Heir(name="Spouse", relation="spouse"),
        Heir(
            name="Sibling 1",
            relation="collateral",
            degree=2,
            blood="full",
            disqualified=True,
            descendants=[
                Heir(name="Nephew 1", relation="collateral", degree=3, blood="na"),
                Heir(name="Niece 1", relation="collateral", degree=3, blood="na"),
            ],
        ),
        Heir(name="Sibling 2", relation="collateral", degree=2, blood="full"),
    ]

    shares, combo = calculate_intestate_shares_with_disqualifications(net, heirs)

    # Top-level combo 14: spouse & legitimate brothers/sisters
    assert combo.number == 14
    # Spouse gets 1/2
    assert_amounts_close(shares["Spouse"], Decimal("500000.00"))
    # Collaterals half = 500,000, split between two siblings (one real, one placeholder)
    # Sibling 2 keeps 250,000, placeholder's 250,000 goes to two degree-3 descendants
    assert_amounts_close(shares["Sibling 2"], Decimal("250000.00"))
    assert_amounts_close(shares["Nephew 1"], Decimal("125000.00"))
    assert_amounts_close(shares["Niece 1"], Decimal("125000.00"))
    assert_amounts_close(sum(shares.values()), net)
