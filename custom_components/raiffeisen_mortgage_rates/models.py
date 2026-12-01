"""Normalize the supplied API schema, independently of Home Assistant."""
from dataclasses import dataclass
import math
from typing import Any
from .const import TYPE_GROUPS

class ApiDataError(ValueError):
    """Invalid or ambiguous API data."""

@dataclass(frozen=True)
class MortgageRate:
    key: str
    group: str
    product_type: str
    duration_months: int | None
    rate: float | None
    attributes: dict[str, Any]

def number(value: Any, field: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ApiDataError(f"{field} must be a JSON number")
    if not math.isfinite(value):
        raise ApiDataError(f"{field} must be finite")
    return float(value)

def parse_products(payload: Any) -> dict[str, MortgageRate]:
    """Missing/unpublished values are unavailable, never zero.

    Unknown product types are ignored; duplicate identities are rejected.
    An empty list is a valid removal snapshot after initial setup.
    """
    if not isinstance(payload, list):
        raise ApiDataError("Expected a JSON product list")
    result = {}
    for product in payload:
        if not isinstance(product, dict):
            raise ApiDataError("Each product must be an object")
        typ = product.get("type")
        if not isinstance(typ, str) or typ not in TYPE_GROUPS:
            continue
        variants = product.get("variants")
        if not isinstance(variants, list):
            raise ApiDataError(f"{typ}: variants must be a list")
        published = True
        for flag in ("ratesPublished", "isRatePublished"):
            if flag in product:
                if not isinstance(product[flag], bool):
                    raise ApiDataError(f"{flag} must be boolean")
                published = published and product[flag]
        for variant in variants:
            if not isinstance(variant, dict):
                raise ApiDataError("Each variant must be an object")
            months = variant.get("durationInMonths")
            if months is not None and (isinstance(months, bool) or not isinstance(months, int) or months <= 0):
                raise ApiDataError("durationInMonths must be a positive integer")
            if typ in ("FIXED", "SARON", "SARONFLEX") and months is None:
                raise ApiDataError(f"{typ}: durationInMonths is required")
            key = f"{typ.lower()}_{months if months is not None else 'open'}"
            if key in result:
                raise ApiDataError(f"Duplicate variant: {key}")
            rate = number(variant.get("rate"), "rate") if published else None
            attrs = {
                "product_type": typ, "duration_in_months": months,
                "rate_published": published,
                "rate_fixation_datetime": variant.get("rateFixationDateTime", product.get("rateFixationDateTime")),
                "product_rate_fixation_datetime": product.get("rateFixationDateTime"),
                "indicative": TYPE_GROUPS[typ] == "SARON",
            }
            if months is not None:
                attrs["duration_in_years"] = months / 12
            for field in ("minimumLoan", "rateScale", "roundingPolicy", "saronValueDateTime", "saronDailyRate", "saronRefinancingRate"):
                if field in product:
                    attrs[field] = product[field]
            names = product.get("name", {})
            if isinstance(names, dict):
                attrs["product_name"] = names.get("de", typ)
            for field in ("dailyRate", "surcharge"):
                if field in variant:
                    attrs[field] = number(variant[field], field)
            result[key] = MortgageRate(key, TYPE_GROUPS[typ], typ, months, rate, attrs)
    return result
