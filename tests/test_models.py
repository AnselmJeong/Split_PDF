import pytest
from src.pdf_chapter_splitter.core.models import Chapter


class TestChapter:
    def test_chapter_creation(self):
        chapter = Chapter(title="Introduction", start_page=1)
        assert chapter.title == "Introduction"
        assert chapter.start_page == 1
        assert chapter.end_page is None
    
    def test_chapter_with_end_page(self):
        chapter = Chapter(title="Chapter 1", start_page=5, end_page=15)
        assert chapter.end_page == 15
    
    def test_page_range_single_page(self):
        chapter = Chapter(title="Introduction", start_page=1)
        assert chapter.page_range == "Page 1"
    
    def test_page_range_multiple_pages(self):
        chapter = Chapter(title="Chapter 1", start_page=5, end_page=15)
        assert chapter.page_range == "Pages 5-15"
    
    def test_str_representation(self):
        chapter = Chapter(title="Introduction", start_page=1, end_page=5)
        expected = "Chapter: Introduction (Pages 1-5)"
        assert str(chapter) == expected