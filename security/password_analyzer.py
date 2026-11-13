"""
KeyPhantom - Password Analyzer

Offline password security analysis engine.
"""

import re
import string


class PasswordAnalyzer:

    COMMON_PASSWORDS = {
        "password",
        "password123",
        "123456",
        "12345678",
        "qwerty",
        "admin",
        "admin123",
        "welcome",
        "letmein",
        "iloveyou",
    }

    def analyze(self, password):

        if not isinstance(password, str):
            raise TypeError("Password must be a string.")

        if not password:
            return {
                "score": 0,
                "strength": "Empty",
                "issues": ["Password cannot be empty."],
                "suggestions": [
                    "Enter a password to analyze."
                ],
                "details": {}
            }

        score = 0
        issues = []
        suggestions = []

        length = len(password)

        # Character analysis

        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)

        has_special = any(
            not c.isalnum() and not c.isspace()
            for c in password
        )

        has_space = any(c.isspace() for c in password)

        character_types = sum([
            has_upper,
            has_lower,
            has_digit,
            has_special
        ])

        # Length score

        if length >= 16:
            score += 40
        elif length >= 12:
            score += 32
        elif length >= 8:
            score += 22
        elif length >= 6:
            score += 12
        else:
            score += 5

            issues.append(
                "Password is too short."
            )

            suggestions.append(
                "Use at least 12 characters."
            )

        # Character diversity

        score += character_types * 10

        if not has_upper:
            issues.append(
                "No uppercase letters detected."
            )

        if not has_lower:
            issues.append(
                "No lowercase letters detected."
            )

        if not has_digit:
            issues.append(
                "No numbers detected."
            )

        if not has_special:
            issues.append(
                "No special characters detected."
            )

        if character_types < 3:
            suggestions.append(
                "Use a mix of letters, numbers and symbols."
            )

        # Common password detection

        if password.lower() in self.COMMON_PASSWORDS:

            score = 0

            issues.append(
                "This is a commonly used password."
            )

            suggestions.append(
                "Avoid commonly used passwords."
            )

        # Repeated character detection

        if re.search(r"(.)\1{2,}", password):

            score -= 15

            issues.append(
                "Repeated characters detected."
            )

            suggestions.append(
                "Avoid excessive repeated characters."
            )

        # Sequential number detection

        if re.search(
            r"0123|1234|2345|3456|4567|5678|6789",
            password
        ):

            score -= 10

            issues.append(
                "Sequential number pattern detected."
            )

        # Keyboard pattern detection

        keyboard_patterns = [
            "qwerty",
            "asdf",
            "zxcv",
            "qwert",
            "12345",
        ]

        if any(
            pattern in password.lower()
            for pattern in keyboard_patterns
        ):

            score -= 15

            issues.append(
                "Common keyboard pattern detected."
            )

        # Personal information warning

        if has_space:

            issues.append(
                "Password contains whitespace."
            )

        # Final score

        score = max(0, min(100, score))

        if score >= 80:
            strength = "Very Strong"

        elif score >= 60:
            strength = "Strong"

        elif score >= 40:
            strength = "Moderate"

        elif score >= 20:
            strength = "Weak"

        else:
            strength = "Very Weak"

        if not suggestions and score >= 80:

            suggestions.append(
                "Good password structure. "
                "Use a unique password for every account."
            )

        return {

            "score": score,

            "strength": strength,

            "issues": issues,

            "suggestions": suggestions,

            "details": {

                "length": length,

                "uppercase": has_upper,

                "lowercase": has_lower,

                "numbers": has_digit,

                "special_characters": has_special,

                "character_types": character_types,

            }

        }