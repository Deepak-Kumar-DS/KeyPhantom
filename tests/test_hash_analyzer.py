import pytest

from engines.hash_analyzer import HashAnalyzer


@pytest.fixture
def analyzer():
    return HashAnalyzer()


def test_empty_hash(analyzer):

    result = analyzer.analyze("")

    assert result["format"] == "Unknown"
    assert result["candidates"] == []


def test_md5_hash(analyzer):

    result = analyzer.analyze(
        "5d41402abc4b2a76b9719d911017c592"
    )

    assert result["format"] == "Hexadecimal Hash"
    assert "MD5" in result["candidates"]


def test_sha1_hash(analyzer):

    result = analyzer.analyze(
        "a" * 40
    )

    assert "SHA-1" in result["candidates"]


def test_sha256_hash(analyzer):

    result = analyzer.analyze(
        "a" * 64
    )

    assert "SHA-256" in result["candidates"]


def test_sha512_hash(analyzer):

    result = analyzer.analyze(
        "a" * 128
    )

    assert "SHA-512" in result["candidates"]


def test_unknown_hash(analyzer):

    result = analyzer.analyze(
        "this_is_not_a_supported_hash"
    )

    assert result["format"] == "Unknown"


def test_hash_with_spaces(analyzer):

    result = analyzer.analyze(
        "  5d41402abc4b2a76b9719d911017c592  "
    )

    assert result["length"] == 32


def test_invalid_input(analyzer):

    with pytest.raises(TypeError):
        analyzer.analyze(12345)
