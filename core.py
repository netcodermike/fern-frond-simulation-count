"""Count a finite, deterministic branching recurrence without materializing the tree."""

from collections import Counter
from decimal import Decimal
from fractions import Fraction

QUANTUM = Decimal("0.000001")


def measure(value, name, maximum):
    if type(value) not in (int, Decimal):
        raise ValueError(f"{name} must be a decimal number")
    number = Decimal(value)
    if not number.is_finite() or not 0 < number <= maximum or number.quantize(QUANTUM) != number:
        raise ValueError(f"{name} must be positive, at most {maximum}, and use up to six decimal places")
    return Fraction(number)


def integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer from {low} to {high}")
    return value


def analyze(data):
    initial = measure(data.get("initial_length_mm"), "initial_length_mm", 1_000_000)
    cutoff = measure(data.get("minimum_length_mm"), "minimum_length_mm", initial)
    depth = integer(data.get("maximum_depth"), "maximum_depth", 0, 24)
    rules = data.get("children")
    if not isinstance(rules, list) or not 1 <= len(rules) <= 4:
        raise ValueError("children must contain one to four branching rules")
    branches = []
    for rule in rules:
        if not isinstance(rule, dict):
            raise ValueError("every branching rule must be an object")
        copies = integer(rule.get("copies"), "copies", 1, 12)
        ratio = measure(rule.get("ratio"), "ratio", Fraction(999999, 1000000))
        branches.append((copies, ratio))

    tiers = []
    copies_per_frond = sum(copies for copies, _ in branches)
    population = Counter({initial: 1})
    for tier in range(depth + 1):
        if not population:
            break
        children = Counter()
        taper_tips = depth_tips = taper_pruned = depth_pruned = 0
        for length, count in population.items():
            eligible = []
            for copies, ratio in branches:
                child_length = length * ratio
                if child_length >= cutoff:
                    eligible.append((child_length, copies))
            eligible_copies = sum(copies for _, copies in eligible)
            taper_pruned += (copies_per_frond - eligible_copies) * count
            if not eligible:
                taper_tips += count
            elif tier == depth:
                depth_tips += count
                depth_pruned += eligible_copies * count
            else:
                for child_length, copies in eligible:
                    children[child_length] += count * copies
        tiers.append({
            "tier": tier, "fronds": sum(population.values()), "tips": taper_tips + depth_tips,
            "taper_tips": taper_tips, "depth_tips": depth_tips,
            "taper_pruned_children": taper_pruned, "depth_pruned_children": depth_pruned,
            "min_length_mm": float(round(min(population), 6)), "max_length_mm": float(round(max(population), 6)),
        })
        population = children

    return {
        "total_fronds": sum(row["fronds"] for row in tiers),
        "total_tips": sum(row["tips"] for row in tiers),
        "taper_tips": sum(row["taper_tips"] for row in tiers),
        "depth_tips": sum(row["depth_tips"] for row in tiers),
        "taper_pruned_children": sum(row["taper_pruned_children"] for row in tiers),
        "depth_pruned_children": sum(row["depth_pruned_children"] for row in tiers),
        "tiers": tiers,
    }


def format_length(length):
    return f"{length:.6f}".rstrip("0").rstrip(".")


def render(report, show_pruning=False):
    lines = [f'{report["total_fronds"]:,} fronds | {report["total_tips"]:,} tips',
             f'{report["taper_tips"]:,} at the taper cutoff | {report["depth_tips"]:,} at the depth limit',
             "", f'{"Tier":<5} {"Fronds":>16} {"Tips":>16}   Length range (mm)']
    for row in report["tiers"][:12]:
        lines.append(f'{row["tier"]:<5} {row["fronds"]:>16,} {row["tips"]:>16,}'
                     f'   {format_length(row["min_length_mm"])} to {format_length(row["max_length_mm"])}')
    if len(report["tiers"]) > 12:
        lines.append(f'... {len(report["tiers"]) - 12} more tiers in --json.')
    if show_pruning:
        lines.append("")
        lines.append(f'{report["taper_pruned_children"]:,} candidate children below taper cutoff'
                     f' | {report["depth_pruned_children"]:,} eligible children beyond depth limit')
    return "\n".join(lines)
