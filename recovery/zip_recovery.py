"""
KeyPhantom - ZIP File Recovery Engine

Features:
- ZIP archive validation
- Encryption detection
- Local wordlist loading
- Duplicate candidate removal
- Password verification
- Recovery attempt tracking
- Live progress callback
- Cooperative cancellation support

For authorized recovery of locally owned files only.
"""

import os
import zipfile
import zlib


class ZIPRecovery:

    def __init__(self):
        self.attempts = 0
        self.found_password = None
        self.zip_path = None

    # -----------------------------------------
    # Validate ZIP File
    # -----------------------------------------

    def validate_zip(self, zip_path):

        if not os.path.exists(zip_path):
            return {
                "success": False,
                "message": "ZIP file does not exist."
            }

        if not os.path.isfile(zip_path):
            return {
                "success": False,
                "message": "Provided path is not a file."
            }

        if not zipfile.is_zipfile(zip_path):
            return {
                "success": False,
                "message": "Invalid ZIP archive."
            }

        try:
            with zipfile.ZipFile(zip_path, "r") as archive:

                files = archive.infolist()

                encrypted_files = [
                    item.filename
                    for item in files
                    if item.flag_bits & 0x1
                ]

                return {
                    "success": True,
                    "message": "Valid ZIP archive.",
                    "file_count": len(files),
                    "encrypted": len(encrypted_files) > 0,
                    "encrypted_files": encrypted_files
                }

        except (OSError, zipfile.BadZipFile) as error:

            return {
                "success": False,
                "message": str(error)
            }

    # -----------------------------------------
    # Load Local Wordlist
    # -----------------------------------------

    def load_wordlist(self, wordlist_path):

        if not os.path.exists(wordlist_path):
            raise FileNotFoundError(
                "Wordlist file does not exist."
            )

        if not os.path.isfile(wordlist_path):
            raise ValueError(
                "Wordlist path is not a file."
            )

        candidates = []
        seen = set()

        with open(
            wordlist_path,
            "r",
            encoding="utf-8-sig",
            errors="replace"
        ) as file:

            for line in file:

                password = line.rstrip("\r\n")

                if not password:
                    continue

                if password not in seen:
                    seen.add(password)
                    candidates.append(password)

        return candidates

    # -----------------------------------------
    # Verify One Password
    # -----------------------------------------

    def verify_password(self, zip_path, password):

        try:

            password_bytes = password.encode("utf-8")

            with zipfile.ZipFile(zip_path, "r") as archive:

                encrypted_files = [
                    item
                    for item in archive.infolist()
                    if item.flag_bits & 0x1
                ]

                if not encrypted_files:
                    return False

                for item in encrypted_files:

                    with archive.open(
                        item,
                        "r",
                        pwd=password_bytes
                    ) as file:

                        # Read the complete file.
                        # This also verifies its CRC.
                        while file.read(1024 * 1024):
                            pass

            return True

        except (
            RuntimeError,
            zipfile.BadZipFile,
            NotImplementedError,
            OSError,
            EOFError,
            ValueError,
            zlib.error
        ):

            return False

    # -----------------------------------------
    # Recovery Progress Callback
    # -----------------------------------------

    @staticmethod
    def _report_progress(
        progress_callback,
        attempts,
        total_candidates,
        current_candidate
    ):

        if progress_callback is None:
            return

        progress_callback(
            attempts,
            total_candidates,
            current_candidate
        )

    # -----------------------------------------
    # Recover ZIP Password
    # -----------------------------------------

    def recover_password(
        self,
        zip_path,
        wordlist_path,
        progress_callback=None,
        cancel_check=None
    ):

        self.attempts = 0
        self.found_password = None
        self.zip_path = zip_path

        # -------------------------------------
        # Validate ZIP
        # -------------------------------------

        validation = self.validate_zip(zip_path)

        if not validation["success"]:

            return {
                "success": False,
                "status": "invalid_zip",
                "message": validation["message"],
                "attempts": 0
            }

        # -------------------------------------
        # Check Encryption
        # -------------------------------------

        if not validation["encrypted"]:

            return {
                "success": False,
                "status": "not_encrypted",
                "message": (
                    "This ZIP file does not appear to be encrypted."
                ),
                "attempts": 0
            }

        # -------------------------------------
        # Load Candidates
        # -------------------------------------

        try:

            candidates = self.load_wordlist(
                wordlist_path
            )

        except (OSError, ValueError) as error:

            return {
                "success": False,
                "status": "wordlist_error",
                "message": str(error),
                "attempts": 0
            }

        if not candidates:

            return {
                "success": False,
                "status": "empty_wordlist",
                "message": "No password candidates found.",
                "attempts": 0,
                "total_candidates": 0
            }

        total_candidates = len(candidates)

        # -------------------------------------
        # Test Candidates
        # -------------------------------------

        for password in candidates:

            # Check cancellation before next attempt.
            if cancel_check is not None and cancel_check():

                return {
                    "success": False,
                    "status": "cancelled",
                    "message": "Recovery was cancelled by the user.",
                    "attempts": self.attempts,
                    "total_candidates": total_candidates
                }

            self.attempts += 1

            password_found = self.verify_password(
                zip_path,
                password
            )

            # Report progress after each attempt.
            self._report_progress(
                progress_callback,
                self.attempts,
                total_candidates,
                password
            )

            if password_found:

                self.found_password = password

                return {
                    "success": True,
                    "status": "password_found",
                    "message": "ZIP password recovered successfully.",
                    "password": password,
                    "attempts": self.attempts,
                    "total_candidates": total_candidates
                }

        # -------------------------------------
        # Recovery Completed - Not Found
        # -------------------------------------

        return {
            "success": False,
            "status": "not_found",
            "message": (
                "No matching password found in the wordlist."
            ),
            "attempts": self.attempts,
            "total_candidates": total_candidates
        }