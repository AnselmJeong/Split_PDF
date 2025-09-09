import pytest
from src.pdf_chapter_splitter.core.patterns import ChapterPatternDetector


class TestChapterPatternDetector:
    def setup_method(self):
        self.detector = ChapterPatternDetector()
    
    def test_korean_chapter_pattern(self):
        text = "제1장 서론"
        matches = self.detector.detect_potential_chapters(text)
        assert len(matches) == 1
        assert matches[0][1] == "1"  # chapter number
        assert matches[0][2] == "서론"  # title
    
    def test_english_chapter_pattern(self):
        text = "Chapter 1: Introduction"
        matches = self.detector.detect_potential_chapters(text)
        assert len(matches) == 1
        assert matches[0][1] == "1"
        assert matches[0][2] == "Introduction"
    
    def test_multiple_chapters(self):
        text = """Chapter 1: Introduction
        
        Some content here...
        
        Chapter 2: Background
        
        More content..."""
        
        matches = self.detector.detect_potential_chapters(text)
        assert len(matches) == 2
        assert matches[0][2] == "Introduction"
        assert matches[1][2] == "Background"
    
    def test_title_cleaning(self):
        dirty_title = "   Introduction to Python Programming   "
        clean_title = self.detector._clean_title(dirty_title)
        assert clean_title == "Introduction to Python Programming"
    
    def test_filters_short_titles(self):
        text = "Chapter 1: Hi"
        matches = self.detector.detect_potential_chapters(text)
        assert len(matches) == 0  # Too short, should be filtered out