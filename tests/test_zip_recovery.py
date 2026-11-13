"""
KeyPhantom - ZIP Recovery Engine Tests
"""

import zipfile

import pytest

from recovery.zip_recovery import ZIPRecovery


@pytest.fixture
def recovery():
    return ZIPRecovery()


@pytest.fixture
def normal_zip(tmp_path):

    zip_path = tmp_path / "test.zip"

    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("hello.txt", "Hello KeyPhantom!")

    return str(zip_path)


@pytest.fixture
def wordlist(tmp_path):

    wordlist_path = tmp_path / "passwords.txt"

    wordlist_path.write_text(
        "password123\n"
        "admin123\n"
        "hello123\n"
        "password123\n",
        encoding="utf-8"
    )

    return str(wordlist_path)


# -----------------------------------------
# ZIP Validation Tests
# -----------------------------------------

def test_valid_zip(recovery, normal_zip):

    result = recovery.validate_zip(normal_zip)

    assert result["success"] is True
    assert result["file_count"] == 1
    assert result["encrypted"] is False


def test_invalid_zip(recovery, tmp_path):

    invalid_file = tmp_path / "invalid.zip"
    invalid_file.write_text("This is not a ZIP file.")

    result = recovery.validate_zip(str(invalid_file))

    assert result["success"] is False


def test_missing_zip(recovery):

    result = recovery.validate_zip(
        "non_existing_file.zip"
    )

    assert result["success"] is False


# -----------------------------------------
# Wordlist Tests
# -----------------------------------------

def test_load_wordlist(recovery, wordlist):

    candidates = recovery.load_wordlist(wordlist)

    assert len(candidates) == 3
    assert "password123" in candidates
    assert "admin123" in candidates


def test_remove_duplicate_passwords(
    recovery,
    wordlist
):

    candidates = recovery.load_wordlist(wordlist)

    assert candidates.count("password123") == 1


def test_empty_wordlist(recovery, tmp_path):

    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")

    candidates = recovery.load_wordlist(str(empty_file))

    assert candidates == []


def test_missing_wordlist(recovery):

    with pytest.raises(FileNotFoundError):

        recovery.load_wordlist(
            "missing_wordlist.txt"
        )


# -----------------------------------------
# Recovery Tests
# -----------------------------------------

def test_unencrypted_zip_recovery(
    recovery,
    normal_zip,
    wordlist
):

    result = recovery.recover_password(
        normal_zip,
        wordlist
    )

    assert result["success"] is False
    assert result["status"] == "not_encrypted"


def test_invalid_zip_recovery(
    recovery,
    tmp_path,
    wordlist
):

    invalid_file = tmp_path / "invalid.zip"
    invalid_file.write_text("Invalid ZIP")

    result = recovery.recover_password(
        str(invalid_file),
        wordlist
    )

    assert result["success"] is False
    assert result["status"] == "invalid_zip"


def test_empty_wordlist_recovery(
    recovery,
    normal_zip,
    tmp_path
):

    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")

    result = recovery.recover_password(
        normal_zip,
        str(empty_file)
    )

    # Normal ZIP validation happens before wordlist checking.
    assert result["status"] == "not_encrypted"


# -----------------------------------------
# Simulated Recovery Tests
# -----------------------------------------

def test_password_found(
    recovery,
    tmp_path,
    wordlist
):

    dummy_zip = tmp_path / "dummy.zip"
    dummy_zip.write_text("placeholder")

    # Simulate a valid encrypted ZIP.
    recovery.validate_zip = lambda path: {
        "success": True,
        "encrypted": True,
        "file_count": 1
    }

    # Simulate finding the correct candidate.
    recovery.verify_password = (
        lambda path, password: password == "admin123"
    )

    result = recovery.recover_password(
        str(dummy_zip),
        wordlist
    )

    assert result["success"] is True
    assert result["status"] == "password_found"
    assert result["password"] == "admin123"
    assert result["attempts"] == 2


def test_password_not_found(
    recovery,
    tmp_path,
    wordlist
):

    dummy_zip = tmp_path / "dummy.zip"
    dummy_zip.write_text("placeholder")

    recovery.validate_zip = lambda path: {
        "success": True,
        "encrypted": True,
        "file_count": 1
    }

    recovery.verify_password = lambda path, password: False

    result = recovery.recover_password(
        str(dummy_zip),
        wordlist
    )

    assert result["success"] is False
    assert result["status"] == "not_found"
    assert result["attempts"] == 3