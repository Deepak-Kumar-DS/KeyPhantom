"""
KeyPhantom - Wordlist Manager

Manages local wordlist files.

Features:
- Load wordlists
- Remove duplicates
- Remove empty lines
- Count entries
- Analyze wordlist statistics
- Export cleaned wordlists
"""

from pathlib import Path


class WordlistManager:

    def __init__(self):

        self.entries = []

        self.source_file = None

    # =====================================
    # LOAD WORDLIST
    # =====================================

    def load_wordlist(self, file_path):

        path = Path(file_path)

        if not path.exists():

            raise FileNotFoundError(
                f"Wordlist not found: {path}"
            )

        if not path.is_file():

            raise ValueError(
                "Provided path is not a file."
            )

        loaded_entries = []

        with path.open(
            "r",
            encoding="utf-8-sig",
            errors="replace"
        ) as file:

            for line in file:

                entry = line.strip()

                if entry:

                    loaded_entries.append(entry)

        self.entries = loaded_entries

        self.source_file = path

        return len(self.entries)

    # =====================================
    # REMOVE DUPLICATES
    # =====================================

    def remove_duplicates(self):

        original_count = len(self.entries)

        unique_entries = []

        seen = set()

        for entry in self.entries:

            normalized = entry.casefold()

            if normalized not in seen:

                seen.add(normalized)

                unique_entries.append(entry)

        self.entries = unique_entries

        return original_count - len(self.entries)

    # =====================================
    # REMOVE EMPTY ENTRIES
    # =====================================

    def remove_empty_entries(self):

        original_count = len(self.entries)

        self.entries = [
            entry
            for entry in self.entries
            if entry.strip()
        ]

        return original_count - len(self.entries)

    # =====================================
    # GET STATISTICS
    # =====================================

    def get_statistics(self):

        if not self.entries:

            return {
                "total_entries": 0,
                "unique_entries": 0,
                "minimum_length": 0,
                "maximum_length": 0,
                "average_length": 0,
                "source_file": (
                    str(self.source_file)
                    if self.source_file else None
                )
            }

        lengths = [
            len(entry)
            for entry in self.entries
        ]

        return {

            "total_entries": len(self.entries),

            "unique_entries": len({
                entry.casefold()
                for entry in self.entries
            }),

            "minimum_length": min(lengths),

            "maximum_length": max(lengths),

            "average_length": round(
                sum(lengths) / len(lengths),
                2
            ),

            "source_file": (
                str(self.source_file)
                if self.source_file else None
            )

        }

    # =====================================
    # EXPORT WORDLIST
    # =====================================

    def export_wordlist(self, output_path):

        path = Path(output_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with path.open(
            "w",
            encoding="utf-8"
        ) as file:

            for entry in self.entries:

                file.write(entry + "\n")

        return str(path.resolve())

    # =====================================
    # CLEAR WORDLIST
    # =====================================

    def clear(self):

        self.entries = []

        self.source_file = None