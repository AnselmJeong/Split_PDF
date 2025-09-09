import pdfplumber
import re
from typing import List, Optional, Dict, Any
from pathlib import Path

from .models import Chapter
from .patterns import ChapterPatternDetector


class ChapterAnalyzer:
    def __init__(self):
        self.pattern_detector = ChapterPatternDetector()

    def analyze_pdf(self, pdf_path: Path) -> List[Chapter]:
        chapters = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Extract text from all pages with page numbers
                page_texts = {}
                full_text = ""

                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text() or ""
                    page_texts[page_num] = text
                    full_text += f"\n--- PAGE {page_num} ---\n" + text

                # Detect chapters using improved pattern detection
                chapters = self._detect_chapters(full_text, page_texts)

                # Set end pages for chapters
                chapters = self._set_end_pages(chapters, len(pdf.pages))

        except Exception as e:
            raise Exception(f"Failed to analyze PDF: {str(e)}")

        return chapters

    def _detect_chapters(self, full_text: str, page_texts: Dict[int, str]) -> List[Chapter]:
        chapters = []

        # Use the improved pattern detector on full text
        matches = self.pattern_detector.detect_potential_chapters(full_text)

        for match in matches:
            # Handle both old and new tuple formats
            if len(match) == 5:
                position, chapter_num, title, source_method, toc_page = match
            else:
                position, chapter_num, title, source_method = match
                toc_page = None

            if source_method == "toc":
                # For TOC matches, use TOC page number if available, otherwise search content
                if toc_page and toc_page.isdigit():
                    # Apply page offset correction
                    corrected_page = self._apply_page_offset(int(toc_page), title, chapter_num, page_texts)
                    actual_page = corrected_page
                else:
                    actual_page = self._find_chapter_start_page(title, chapter_num, page_texts)
            else:
                # For direct heading matches, use the position-based method
                actual_page = self._find_page_for_position(position, full_text)

            # Create chapter
            chapter = Chapter(
                title=title,
                start_page=actual_page,
                metadata={"detection_method": source_method, "chapter_number": chapter_num, "toc_page": toc_page},
            )
            chapters.append(chapter)

        # Remove duplicates and sort by chapter number (preserving original order)
        chapters = self._deduplicate_chapters(chapters)

        # Sort by chapter number if available, otherwise by start page
        def sort_key(chapter):
            try:
                chapter_num = chapter.metadata.get("chapter_number", "999")
                return int(chapter_num)
            except (ValueError, TypeError):
                return chapter.start_page

        chapters.sort(key=sort_key)

        return chapters

    def _find_chapter_start_page(self, title: str, chapter_num: str, page_texts: Dict[int, str]) -> int:
        """Find the actual page where a chapter starts by searching for the chapter title."""

        # Skip pages that likely contain TOC (pages 1-20 typically, more conservative)
        search_pages = {k: v for k, v in page_texts.items() if k > 20}

        # For later chapters (8+), be more selective about search range
        try:
            chapter_number = int(chapter_num)
            if chapter_number >= 8:
                # For later chapters, search from a reasonable starting point
                min_page = max(21, 100 + (chapter_number - 8) * 15)
                search_pages = {k: v for k, v in page_texts.items() if k >= min_page}
        except ValueError:
            pass

        # Primary method: Check if page starts with the chapter number (highest priority for exact matches)
        for page_num, text in search_pages.items():
            if not text.strip():
                continue

            text_lines = text.split("\n")
            if len(text_lines) > 0:
                first_line = text_lines[0].strip().lower()
                chapter_lower = chapter_num.lower()

                # Check various formats: "1", "1.", "I", "I.", "Chapter 1", etc.
                if (
                    first_line == chapter_lower
                    or first_line == f"{chapter_lower}."
                    or first_line == f"chapter {chapter_lower}"
                    or first_line.startswith(f"{chapter_lower} ")
                    or first_line.endswith(f" {chapter_lower}")
                ):
                    return page_num

        # Enhanced method: Look for chapter number in first few lines (more flexible)
        for page_num, text in search_pages.items():
            if not text.strip():
                continue

            text_lines = text.split("\n")[:3]  # Check first 3 lines
            for line in text_lines:
                line_clean = line.strip()
                if line_clean == chapter_num:
                    return page_num

        # Secondary method: Look for exact title match in the page text (including multiline titles)
        title_words = title.split()
        if len(title_words) >= 2:
            # Create multiple search patterns for better matching
            patterns_to_try = []

            # Pattern 1: First 3 words
            if len(title_words) >= 3:
                title_start = " ".join(title_words[:3])
                patterns_to_try.append(re.compile(rf"\b{re.escape(title_start)}\b", re.IGNORECASE))

            # Pattern 2: First 2 words (more flexible)
            title_start_2 = " ".join(title_words[:2])
            patterns_to_try.append(re.compile(rf"\b{re.escape(title_start_2)}\b", re.IGNORECASE))

            # Pattern 3: Key words from the title (excluding common words)
            common_words = {"the", "of", "and", "to", "a", "an", "in", "on", "at", "for", "with", "by"}
            key_words = [word for word in title_words if word.lower() not in common_words and len(word) > 3]
            if key_words:
                key_pattern = "|".join(re.escape(word) for word in key_words[:3])
                patterns_to_try.append(re.compile(rf"\b({key_pattern})\b", re.IGNORECASE))

            for pattern in patterns_to_try:
                for page_num, text in search_pages.items():
                    if not text.strip():
                        continue

                    # Skip if this looks like a TOC page (has multiple chapter references)
                    chapter_count = len(re.findall(r"\b(?:Chapter|chapter|\d+\.|\d+\s+[A-Z])", text))

                    # More aggressive TOC detection
                    toc_indicators = len(
                        re.findall(
                            r"\b(contents|table\s+of\s+contents|part\s+[ivx]+|epilogue|bibliography|glossary|index)\b",
                            text,
                            re.IGNORECASE,
                        )
                    )
                    consecutive_numbers = len(re.findall(r"\b\d+\s+[A-Z][^.]*\n\s*\d+\s+[A-Z]", text))

                    if (
                        chapter_count > 5  # Many chapter references
                        or toc_indicators > 0  # Contains TOC keywords
                        or consecutive_numbers > 2
                    ):  # Has sequential numbered entries
                        continue

                    # Check both regular text and normalized text (without line breaks)
                    if pattern.search(text) or self._find_multiline_title_match(pattern, text):
                        return page_num

        # Fallback: estimate based on chapter number and document structure
        try:
            chapter_number = int(chapter_num)
            total_pages = max(page_texts.keys()) if page_texts else 50

            # Estimate chapter distribution more intelligently
            # Assume TOC takes 15 pages, then chapters are distributed evenly
            content_pages = total_pages - 15
            estimated_pages_per_chapter = max(5, content_pages // max(1, chapter_number))

            estimated_page = 16 + (chapter_number - 1) * estimated_pages_per_chapter
            return min(estimated_page, total_pages)
        except ValueError:
            # If chapter_num is not a number, return a reasonable default
            return min(25, max(page_texts.keys()) if page_texts else 25)

    def _find_multiline_title_match(self, pattern: re.Pattern, page_text: str) -> bool:
        """
        Find title matches that span multiple lines.
        This handles cases where chapter titles are broken across multiple lines.
        """
        # Method 1: Remove all line breaks and search in the continuous text
        normalized_text = re.sub(r"\s*\n\s*", " ", page_text)
        if pattern.search(normalized_text):
            return True

        # Method 2: Look for title parts in consecutive lines near the top of the page
        lines = page_text.split("\n")[:10]  # Check first 10 lines

        # Join consecutive non-empty lines and search
        for i in range(len(lines) - 1):
            for j in range(i + 1, min(i + 4, len(lines))):  # Check up to 3 lines ahead
                combined_lines = " ".join(line.strip() for line in lines[i : j + 1] if line.strip())
                if combined_lines and pattern.search(combined_lines):
                    return True

        # Method 3: Look for title components scattered in nearby lines
        # Extract all words from the first few lines
        first_lines_text = " ".join(lines[:8])
        if pattern.search(first_lines_text):
            return True

        return False

    def _apply_page_offset(self, toc_page: int, title: str, chapter_num: str, page_texts: Dict[int, str]) -> int:
        """
        Apply page offset correction when TOC page numbers don't match PDF page numbers.
        This happens when the PDF has front matter (covers, prefaces, etc.) that aren't counted in the TOC.
        """
        total_pdf_pages = max(page_texts.keys()) if page_texts else 50

        # If TOC page number is way larger than PDF pages, it's likely book pagination vs PDF pagination
        if toc_page > total_pdf_pages:
            # TOC uses book pagination, we need to find the chapter by content search
            return self._find_chapter_start_page(title, chapter_num, page_texts)

        # First, try to use the TOC page number as-is
        if toc_page in page_texts:
            # Check if this page actually contains the chapter
            page_text = page_texts[toc_page]
            if self._page_contains_chapter(page_text, title, chapter_num):
                return toc_page

        # If direct match fails, try to find the actual page by searching around the TOC page
        search_range = min(10, total_pdf_pages // 4)  # Search within reasonable range

        # Search forward and backward from the TOC page
        for offset in range(-search_range, search_range + 1):
            candidate_page = toc_page + offset
            if candidate_page in page_texts and candidate_page > 0:
                page_text = page_texts[candidate_page]
                if self._page_contains_chapter(page_text, title, chapter_num):
                    return candidate_page

        # If still no match, fall back to content-based search
        return self._find_chapter_start_page(title, chapter_num, page_texts)

    def _page_contains_chapter(self, page_text: str, title: str, chapter_num: str) -> bool:
        """Check if a page contains the expected chapter content."""
        if not page_text.strip():
            return False

        # Check for title match (first few words) - including multiline support
        title_words = title.split()[:3]
        if len(title_words) >= 2:
            title_start = " ".join(title_words)

            # Direct search in page text
            if title_start.lower() in page_text.lower():
                return True

            # Multiline search - normalize line breaks
            normalized_text = re.sub(r"\s*\n\s*", " ", page_text)
            if title_start.lower() in normalized_text.lower():
                return True

            # Search in combined first few lines
            lines = page_text.split("\n")[:8]
            combined_first_lines = " ".join(line.strip() for line in lines if line.strip())
            if title_start.lower() in combined_first_lines.lower():
                return True

        # Check for chapter number at the start of the page
        lines = page_text.split("\n")[:5]  # Check first few lines
        for line in lines:
            line = line.strip()
            if line == chapter_num or line == f"{chapter_num}." or line.lower() == chapter_num.lower():
                return True

        return False

    def _estimate_page_with_offset(self, toc_page: int, page_texts: Dict[int, str]) -> int:
        """Estimate the actual page number when TOC page doesn't match."""
        total_pages = max(page_texts.keys()) if page_texts else 50

        # Common offsets: PDF page numbers often start counting from cover/title pages
        # while TOC may start from the first content page
        common_offsets = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, -1, -2, -3]

        for offset in common_offsets:
            estimated_page = toc_page + offset
            if 1 <= estimated_page <= total_pages:
                return estimated_page

        # Fallback: return the TOC page or a reasonable estimate
        return min(max(1, toc_page), total_pages)

    def _find_page_for_position(self, position: int, full_text: str) -> int:
        """Find which page number a text position belongs to."""
        # Count PAGE markers before this position
        text_before = full_text[:position]
        page_markers = text_before.count("--- PAGE ")

        # Return the page number (default to 1 if not found)
        return max(1, page_markers)

    def _deduplicate_chapters(self, chapters: List[Chapter]) -> List[Chapter]:
        seen = set()
        unique_chapters = []

        for chapter in chapters:
            # Create a key based on title similarity and page proximity
            key = (chapter.title.lower().strip(), chapter.start_page)

            if key not in seen:
                seen.add(key)
                unique_chapters.append(chapter)

        return unique_chapters

    def _set_end_pages(self, chapters: List[Chapter], total_pages: int) -> List[Chapter]:
        if not chapters:
            return chapters

        # Set end pages for each chapter
        for i, chapter in enumerate(chapters):
            if i < len(chapters) - 1:
                # End page is one before the next chapter starts
                next_start = chapters[i + 1].start_page
                chapter.end_page = max(chapter.start_page, next_start - 1)
            else:
                # Last chapter goes to the end of the document
                chapter.end_page = total_pages

            # Ensure end page is not before start page
            if chapter.end_page < chapter.start_page:
                chapter.end_page = chapter.start_page

        return chapters

    def preview_chapters(self, pdf_path: Path) -> str:
        try:
            chapters = self.analyze_pdf(pdf_path)

            if not chapters:
                return "No chapters detected in the PDF."

            preview = f"Detected {len(chapters)} chapters:\n\n"

            for i, chapter in enumerate(chapters, 1):
                preview += f"{i}. {chapter}\n"

            return preview

        except Exception as e:
            return f"Error analyzing PDF: {str(e)}"
