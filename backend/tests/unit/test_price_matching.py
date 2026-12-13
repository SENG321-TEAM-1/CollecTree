"""The listing matching rule and the consistency check of ADR-003."""

from decimal import Decimal

import pytest

from app.pricing.providers.matching import (
    consistent_median,
    normalise,
    parse_keyword,
    title_matches,
)

pytestmark = pytest.mark.unit

R34 = parse_keyword("mini gt skyline r34 (762,mgt00762)")


def test_normalise_joins_hyphenated_words_and_splits_on_punctuation() -> None:
    assert normalise("Nissan GT-R (R34) T64-011-JV, 1:64 Kyle's") == [
        "nissan",
        "gtr",
        "r34",
        "t64011jv",
        "1",
        "64",
        "kyles",
    ]


def test_parse_keyword_builds_the_query_and_the_word_groups() -> None:
    keyword = parse_keyword("mini gt porsche (853, MGT-00853) -lbwk")

    assert keyword.query == "mini gt porsche (853,MGT-00853)"
    assert keyword.required[-1] == frozenset({"853", "mgt00853"})
    assert keyword.forbidden == ("lbwk",)


def test_parse_keyword_ignores_empty_groups() -> None:
    assert parse_keyword("skyline () r34").required == (
        frozenset({"skyline"}),
        frozenset({"r34"}),
    )


@pytest.mark.parametrize(
    "title",
    [
        "MINI GT 1:64 Nissan Skyline GT-R R34 V-Spec MGT00762 Lightning Yellow",
        "Mini GT #762 Skyline R34 yellow",
    ],
)
def test_title_with_every_required_word_matches(title: str) -> None:
    assert title_matches(title, R34)


@pytest.mark.parametrize(
    "title",
    [
        "Mini GT Skyline R34 yellow",  # no catalogue number
        "Mini GT Skyline R34 MGT00762 lot of 3",  # several models
        "Mini GT Skyline R34 MGT00762 custom wheels",  # modified
        "Mini GT Skyline R34 MGT00762 chase",  # special edition
        "Mini GT Skyline R34 MGT00762 open box",  # excluded phrase
    ],
)
def test_title_without_a_required_word_or_with_an_excluded_word_does_not_match(
    title: str,
) -> None:
    assert not title_matches(title, R34)


def test_excluded_word_is_allowed_when_the_keyword_requires_it() -> None:
    keyword = parse_keyword("hot wheels civic sth")

    assert title_matches("Hot Wheels Honda Civic STH 2025", keyword)
    assert not title_matches("Hot Wheels Honda Civic 2025", keyword)


def test_forbidden_word_of_the_keyword_excludes_the_title() -> None:
    keyword = parse_keyword("mini gt huracan -evo2")

    assert not title_matches("Mini GT Huracan EVO2 green", keyword)


def _prices(*values: str) -> list[Decimal]:
    return [Decimal(v) for v in values]


def test_median_of_consistent_prices() -> None:
    assert consistent_median(_prices("14", "10", "13", "11", "12")) == Decimal("12.00")


def test_median_is_rounded_to_cents() -> None:
    assert consistent_median(_prices("10", "10.01", "10.02", "10.03")) is None
    assert consistent_median(_prices("10", "10.01", "10.02", "10.03", "10.04", "10.05")) == (
        Decimal("10.03")
    )


def test_fewer_than_five_prices_give_no_price() -> None:
    assert consistent_median(_prices("10", "11", "12", "13")) is None


def test_prices_spread_too_wide_give_no_price() -> None:
    assert consistent_median(_prices("5", "10", "20", "40", "80")) is None


def test_zero_prices_give_no_price() -> None:
    assert consistent_median(_prices("0", "0", "0", "0", "0")) is None
