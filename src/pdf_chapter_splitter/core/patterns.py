import re
import regex
from typing import List, Pattern, Union, Optional, Tuple, Dict


class ChapterPatternDetector:
    def __init__(self):
        # TOC detection patterns
        self.toc_patterns = [
            regex.compile(r"^\s*(contents?|목차|차례)\s*$", re.MULTILINE | re.IGNORECASE),
            regex.compile(r"^\s*table\s+of\s+contents?\s*$", re.MULTILINE | re.IGNORECASE),
        ]

        # English number words mapping
        self.number_words = {
            "one": "1",
            "two": "2",
            "three": "3",
            "four": "4",
            "five": "5",
            "six": "6",
            "seven": "7",
            "eight": "8",
            "nine": "9",
            "ten": "10",
            "eleven": "11",
            "twelve": "12",
            "thirteen": "13",
            "fourteen": "14",
            "fifteen": "15",
            "sixteen": "16",
            "seventeen": "17",
            "eighteen": "18",
            "nineteen": "19",
            "twenty": "20",
            "twenty-one": "21",
            "twenty-two": "22",
            "twenty-three": "23",
            "twenty-four": "24",
            "twenty-five": "25",
        }

        # Roman numeral mapping
        self.roman_numerals = {
            "i": "1",
            "ii": "2",
            "iii": "3",
            "iv": "4",
            "v": "5",
            "vi": "6",
            "vii": "7",
            "viii": "8",
            "ix": "9",
            "x": "10",
            "xi": "11",
            "xii": "12",
            "xiii": "13",
            "xiv": "14",
            "xv": "15",
            "xvi": "16",
            "xvii": "17",
            "xviii": "18",
            "xix": "19",
            "xx": "20",
        }

        # Chapter patterns for TOC parsing - ordered by priority
        # Include optional page numbers at the end
        self.toc_chapter_patterns = [
            # Pattern 1: "Chapter" + English number words with page number (e.g., "Chapter One Title 8")
            regex.compile(
                r"^\s*Chapter\s+(" + "|".join(self.number_words.keys()) + r")\s+(.+?)\s+(\d+)\s*$",
                re.MULTILINE | re.IGNORECASE,
            ),
            # Pattern 2: "Chapter" + English number words with roman page number (e.g., "Chapter One Title xxi")
            regex.compile(
                r"^\s*Chapter\s+(" + "|".join(self.number_words.keys()) + r")\s+(.+?)\s+([ivxlcdm]+)\s*$",
                re.MULTILINE | re.IGNORECASE,
            ),
            # Pattern 3: Roman numerals with optional page number (e.g., "I Title 15", "II Title 67")
            regex.compile(
                r"^\s*(" + "|".join(self.roman_numerals.keys()) + r")\s+(.+?)\s+(\d+)\s*$", re.MULTILINE | re.IGNORECASE
            ),
            # Pattern 4: Numbers with dots and optional page number (e.g., "11. Title 123")
            regex.compile(r"^\s*(\d+)\.\s+(.+?)\s+(\d+)\s*$", re.MULTILINE),
            # Pattern 5: Simple numbers with optional page number (e.g., "1 Title 25")
            regex.compile(r"^\s*(\d+)\s+(.+?)\s+(\d+)\s*$", re.MULTILINE),
            # Pattern 6: English number words with optional page number (e.g., "one Title 31")
            regex.compile(
                r"^\s*(" + "|".join(self.number_words.keys()) + r")\s+(.+?)\s+(\d+)\s*$", re.MULTILINE | re.IGNORECASE
            ),
            # Pattern 7: "Chapter" + English number words, no page number (e.g., "Chapter One Title")
            regex.compile(
                r"^\s*Chapter\s+(" + "|".join(self.number_words.keys()) + r")\s+(.+?)$", re.MULTILINE | re.IGNORECASE
            ),
            # Pattern 8: Roman numerals, no page number (e.g., "I Title", "II Title")
            regex.compile(
                r"^\s*(" + "|".join(self.roman_numerals.keys()) + r")\s+(.+?)$", re.MULTILINE | re.IGNORECASE
            ),
            # Pattern 9: Numbers with dots, no page number (e.g., "11. Title")
            regex.compile(r"^\s*(\d+)\.\s+(.+?)$", re.MULTILINE),
            # Pattern 10: Simple numbers, no page number (e.g., "1 Title")
            regex.compile(r"^\s*(\d+)\s+(.+?)$", re.MULTILINE),
            # Pattern 11: Chapter with number prefix (e.g., "Chapter 1 Title")
            regex.compile(r"^\s*Chapter\s+(\d+)\s+(.+?)$", re.MULTILINE | re.IGNORECASE),
            # Pattern 12: Korean chapter patterns
            regex.compile(r"^\s*(?:제\s*)?(\d+)\s*장\s+(.+?)$", re.MULTILINE | re.IGNORECASE),
            # Pattern 13: English number words, no page number (e.g., "one Title")
            regex.compile(r"^\s*(" + "|".join(self.number_words.keys()) + r")\s+(.+?)$", re.MULTILINE | re.IGNORECASE),
        ]

        # Part patterns (separate, lower priority)
        self.toc_part_patterns = [
            regex.compile(r"^\s*Part\s+([IVX]+)\s*:?\s*(.+?)$", re.MULTILINE | re.IGNORECASE),
            regex.compile(r"^\s*(?:제\s*)?([IVX]+)\s*부\s*:?\s*(.+?)$", re.MULTILINE | re.IGNORECASE),
        ]

        # Fallback patterns for direct text scanning
        self.chapter_heading_patterns = [
            # Strong chapter indicators (must be at start of line, isolated)
            regex.compile(r"^\s*Chapter\s+(\d+)\s*[:\-]?\s*(.+)$", re.MULTILINE | re.IGNORECASE),
            regex.compile(r"^\s*CHAPTER\s+(\d+)\s*[:\-]?\s*(.+)$", re.MULTILINE | re.IGNORECASE),
            regex.compile(r"^\s*(?:제\s*)?(\d+)\s*장\s*[:\-]?\s*(.+)$", re.MULTILINE | re.IGNORECASE),
            # Roman numeral patterns
            regex.compile(
                r"^\s*(" + "|".join(self.roman_numerals.keys()) + r")\s*[:\-]?\s*(.+)$", re.MULTILINE | re.IGNORECASE
            ),
            # Number with dot patterns
            regex.compile(r"^\s*(\d+)\.\s*[:\-]?\s*(.+)$", re.MULTILINE),
            # Simple number patterns
            regex.compile(r"^\s*(\d+)\s+(.+)$", re.MULTILINE),
            # English number word patterns
            regex.compile(r"^\s*(" + "|".join(self.number_words.keys()) + r")\s+(.+)$", re.MULTILINE | re.IGNORECASE),
            # Part patterns
            regex.compile(r"^\s*Part\s+([IVX]+)\s*[:\-]?\s*(.+)$", re.MULTILINE | re.IGNORECASE),
            regex.compile(r"^\s*(?:제\s*)?([IVX]+)\s*부\s*[:\-]?\s*(.+)$", re.MULTILINE | re.IGNORECASE),
        ]

    def detect_potential_chapters(self, text: str) -> List[tuple]:
        """
        Main method to detect chapters. Tries TOC first, then fallback patterns.
        Returns list of (position, chapter_num, title, source_method) tuples.
        """
        # First try to find and parse table of contents
        toc_chapters = self._detect_from_toc(text)
        if toc_chapters:
            return toc_chapters

        # Fallback to scanning for chapter headings in full text
        return self._detect_from_headings(text)

    def _detect_from_toc(self, text: str) -> List[tuple]:
        """Find table of contents and extract chapter information."""
        toc_start = self._find_toc_section(text)
        if toc_start is None:
            return []

        # Extract text from TOC section (next ~3000 characters should be enough)
        toc_text = text[toc_start : toc_start + 3000]

        chapters = []

        # Try each pattern in order of priority
        for pattern in self.toc_chapter_patterns:
            for match in pattern.finditer(toc_text):
                chapter_num_raw = match.group(1).lower()
                title = match.group(2).strip()

                # Check if this pattern captured a page number
                page_num = None
                if match.lastindex >= 3:  # Pattern has 3 groups (chapter, title, page)
                    raw_page = match.group(3)
                    # Handle both arabic and roman numeral page numbers
                    if raw_page.isdigit():
                        page_num = raw_page
                    elif re.match(r"^[ivxlcdm]+$", raw_page.lower()):
                        # Convert roman numeral to integer
                        page_num = str(self._roman_to_int(raw_page))
                    else:
                        page_num = raw_page  # Keep as-is for now

                    # Remove page number from title if it was captured there
                    title = re.sub(r"\s+[\divxlcdm]+\s*$", "", title, flags=re.IGNORECASE).strip()

                # Convert number words and roman numerals to digits
                if chapter_num_raw in self.number_words:
                    chapter_num = self.number_words[chapter_num_raw]
                elif chapter_num_raw in self.roman_numerals:
                    chapter_num = self.roman_numerals[chapter_num_raw]
                elif chapter_num_raw.isdigit():
                    chapter_num = chapter_num_raw
                else:
                    # Skip non-numeric chapter numbers for now
                    continue

                # Filter out noise
                if not self._is_valid_chapter_title(title):
                    continue

                # Additional filtering for TOC-specific patterns
                if self._looks_like_toc_noise(title):
                    continue

                title = self._clean_title(title)

                # Create chapter entry with page number if available
                chapter_entry = {
                    "position": toc_start + match.start(),
                    "chapter_num": chapter_num,
                    "title": title,
                    "source_method": "toc",
                    "toc_page": page_num,
                }
                chapters.append(chapter_entry)

        # Remove duplicates based on chapter number and similar titles
        chapters = self._deduplicate_toc_chapters(chapters)

        # Convert back to tuple format for compatibility
        return [
            (ch["position"], ch["chapter_num"], ch["title"], ch["source_method"], ch.get("toc_page"))
            for ch in sorted(chapters, key=lambda x: int(x["chapter_num"]) if x["chapter_num"].isdigit() else 999)
        ]

    def _detect_from_headings(self, text: str) -> List[tuple]:
        """Fallback method: scan full text for chapter headings."""
        chapters = []

        for pattern in self.chapter_heading_patterns:
            for match in pattern.finditer(text):
                chapter_num_raw = match.group(1).lower()
                title = match.group(2).strip()

                # Convert number words and roman numerals to digits
                if chapter_num_raw in self.number_words:
                    chapter_num = self.number_words[chapter_num_raw]
                elif chapter_num_raw in self.roman_numerals:
                    chapter_num = self.roman_numerals[chapter_num_raw]
                elif chapter_num_raw.isdigit():
                    chapter_num = chapter_num_raw
                else:
                    # Skip non-numeric chapter numbers for now
                    continue

                if not self._is_valid_chapter_title(title):
                    continue

                # Additional filtering for non-TOC matches
                if self._looks_like_metadata(title):
                    continue

                title = self._clean_title(title)
                chapters.append((match.start(), chapter_num, title, "heading"))

        return sorted(chapters, key=lambda x: x[0])

    def _find_toc_section(self, text: str) -> Optional[int]:
        """Find the start position of table of contents."""
        for pattern in self.toc_patterns:
            match = pattern.search(text)
            if match:
                return match.start()
        return None

    def _is_valid_chapter_title(self, title: str) -> bool:
        """Check if a title looks like a real chapter title."""
        if len(title) < 3:
            return False
        if title.isdigit():
            return False
        if len(title) > 200:  # Too long to be a title
            return False

        # Skip titles that are just punctuation or very short words
        if re.match(r"^[^\w\s]*$", title):
            return False

        return True

    def _looks_like_metadata(self, title: str) -> bool:
        """Check if title looks like metadata rather than chapter title."""
        metadata_patterns = [
            r"^\d+$",  # Just numbers
            r"^ISBN",  # ISBN numbers
            r"^Page\s+\d+",  # Page numbers
            r"^\d{4}$",  # Years
            r"^Chapter\s+\d+\s*$",  # Just "Chapter X" without title
            r"^[.,:;!?]+",  # Starting with punctuation
            r"^---\s+PAGE\s+\d+\s+---",  # Page markers
            r"^\s*$",  # Empty or whitespace only
        ]

        for pattern in metadata_patterns:
            if re.match(pattern, title, re.IGNORECASE):
                return True

        return False

    def _looks_like_toc_noise(self, title: str) -> bool:
        """Check if title looks like TOC navigation rather than chapter title."""
        toc_noise_patterns = [
            r"^About\s+the\s+Author",
            r"^Preface",
            r"^Foreword",
            r"^Prologue",
            r"^Epilogue",
            r"^Bibliography",
            r"^Index",
            r"^Glossary",
            r"^Endnotes",
            r"^Acknowledgments?",
            r"^Contents?",
            r"^Introduction$",  # Only bare "Introduction"
            r"^---\s+PAGE\s+\d+\s+---",  # Page markers
            r"^Page\s+\d+",  # Page numbers
            r"^\d+$",  # Just numbers
        ]

        for pattern in toc_noise_patterns:
            if re.match(pattern, title, re.IGNORECASE):
                return True

        return False

    def _clean_title(self, title: str) -> str:
        """Clean up chapter title."""
        # Remove extra whitespace
        title = re.sub(r"\s+", " ", title).strip()

        # Remove page numbers at the end (e.g., "Title 123" -> "Title")
        title = re.sub(r"\s+\d+\s*$", "", title)

        # Remove trailing punctuation that might be sentence endings
        title = re.sub(r"[.!?]+$", "", title).strip()

        # Remove leading/trailing quotes or brackets
        title = re.sub(r'^["\'\[\(]+|["\'\]\)]+$', "", title)

        # Limit title length
        if len(title) > 100:
            title = title[:97] + "..."

        return title

    def _roman_to_int(self, roman: str) -> int:
        """Convert roman numeral to integer for page numbers."""
        roman = roman.lower()

        # Basic roman numerals mapping
        roman_values = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100, "d": 500, "m": 1000}

        total = 0
        prev_value = 0

        for char in reversed(roman):
            if char in roman_values:
                value = roman_values[char]
                if value < prev_value:
                    total -= value
                else:
                    total += value
                prev_value = value

        return total

    def _deduplicate_toc_chapters(self, chapters: List[dict]) -> List[dict]:
        """Remove duplicate chapters found by different patterns."""
        seen_chapters = {}
        unique_chapters = []

        for chapter in chapters:
            chapter_num = chapter["chapter_num"]
            # Use chapter number as the primary key for deduplication
            if chapter_num not in seen_chapters:
                seen_chapters[chapter_num] = chapter
                unique_chapters.append(chapter)

        return unique_chapters
