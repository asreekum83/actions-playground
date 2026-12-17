"""Tests for app/version.py. pytest runs every function whose name starts with test_."""

import pytest

from app.version import bump, parse


def test_parse_simple_version():
    assert parse("1.4.2") == (1, 4, 2)


def test_parse_accepts_v_prefix():
    assert parse("v2.0.1") == (2, 0, 1)


def test_bump_patch():
    assert bump("1.4.2", "patch") == "1.4.3"


def test_parse_rejects_bad_version():
    # pytest.raises checks that the code inside FAILS with this error
    with pytest.raises(ValueError):
        parse("1.4")


def test_bump_minor():
    assert bump("1.4.2", "minor") == "1.5.0"


def test_bump_major():
    assert bump("1.4.2", "major") == "2.0.0"
