import pytest

from security.password_analyzer import PasswordAnalyzer


@pytest.fixture
def analyzer():

    return PasswordAnalyzer()


def test_empty_password(analyzer):

    result = analyzer.analyze("")

    assert result["strength"] == "Empty"


def test_strong_password(analyzer):

    result = analyzer.analyze(
        "R8#mK!92vQ@xL5$p"
    )

    assert result["score"] >= 80


def test_common_password(analyzer):

    result = analyzer.analyze("password123")

    assert result["score"] == 0


def test_password_details(analyzer):

    result = analyzer.analyze(
        "Hello@123456"
    )

    assert result["details"]["uppercase"] is True

    assert result["details"]["lowercase"] is True

    assert result["details"]["numbers"] is True


def test_unicode_password(analyzer):

    result = analyzer.analyze(
        "नमस्ते@123ABC"
    )

    assert result["details"]["length"] > 0