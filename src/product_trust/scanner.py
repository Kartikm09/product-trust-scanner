"""Transparent ingredient scanning and alternative ranking."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


CAUTION_RULES = {
    "added sugar": ("nutrition", 12, "Added sugar may not fit low-sugar preferences."),
    "palm oil": ("sourcing", 7, "Palm oil can be a sourcing concern for some buyers."),
    "paraben": ("cosmetic", 10, "Paraben family ingredient; user may prefer paraben-free products."),
    "sodium benzoate": ("preservative", 8, "Common preservative; check preference sensitivity."),
    "artificial color": ("additive", 8, "Artificial color flag for additive-sensitive buyers."),
    "fragrance": ("allergen", 6, "Generic fragrance may be unclear for sensitive users."),
}


@dataclass(frozen=True)
class IngredientFlag:
    ingredient: str
    category: str
    penalty: int
    note: str


@dataclass(frozen=True)
class Alternative:
    name: str
    score: int
    reason: str


@dataclass(frozen=True)
class ProductScan:
    product_name: str
    score: int
    status: str
    flags: tuple[IngredientFlag, ...]
    preference_mismatches: tuple[str, ...]
    alternatives: tuple[Alternative, ...]
    disclaimer: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def scan_product(product: dict[str, Any], alternatives: list[dict[str, Any]]) -> ProductScan:
    ingredients = [item.lower() for item in product.get("ingredients", [])]
    preferences = [item.lower() for item in product.get("preferences", [])]
    flags = tuple(_flags_for(ingredients))
    mismatches = tuple(_preference_mismatches(ingredients, preferences))
    score = max(0, min(100, 100 - sum(flag.penalty for flag in flags) - len(mismatches) * 8))
    status = "strong-fit" if score >= 85 else "review" if score >= 60 else "avoid-for-preferences"
    ranked = tuple(_rank_alternatives(alternatives, preferences)[:5])
    return ProductScan(
        product_name=product.get("name", "Unknown product"),
        score=score,
        status=status,
        flags=flags,
        preference_mismatches=mismatches,
        alternatives=ranked,
        disclaimer="Consumer research only. This is not medical, allergy, or safety advice.",
    )


def _flags_for(ingredients: list[str]) -> list[IngredientFlag]:
    flags: list[IngredientFlag] = []
    joined = " ".join(ingredients)
    for term, (category, penalty, note) in CAUTION_RULES.items():
        if term in joined:
            flags.append(IngredientFlag(term, category, penalty, note))
    return flags


def _preference_mismatches(ingredients: list[str], preferences: list[str]) -> list[str]:
    mismatches: list[str] = []
    joined = " ".join(ingredients)
    if "low sugar" in preferences and "sugar" in joined:
        mismatches.append("low sugar preference conflicts with sugar on label")
    if "paraben free" in preferences and "paraben" in joined:
        mismatches.append("paraben-free preference conflicts with paraben family ingredient")
    if "fragrance free" in preferences and "fragrance" in joined:
        mismatches.append("fragrance-free preference conflicts with generic fragrance")
    return mismatches


def _rank_alternatives(alternatives: list[dict[str, Any]], preferences: list[str]) -> list[Alternative]:
    ranked: list[Alternative] = []
    for item in alternatives:
        ingredients = [ingredient.lower() for ingredient in item.get("ingredients", [])]
        flags = _flags_for(ingredients)
        mismatches = _preference_mismatches(ingredients, preferences)
        badges = [badge.lower() for badge in item.get("badges", [])]
        bonus = sum(4 for preference in preferences if preference in badges)
        score = max(0, min(100, 100 - sum(flag.penalty for flag in flags) - len(mismatches) * 8 + bonus))
        reason = f"{len(flags)} caution flags, {len(mismatches)} preference mismatches"
        ranked.append(Alternative(item.get("name", "Unknown"), score, reason))
    return sorted(ranked, key=lambda alt: alt.score, reverse=True)

