# PDF Chapter Splitter - Product Requirements Document

## 1. Project Overview

### 1.1 Product Name
PDF Chapter Splitter

### 1.2 Product Description
A Python CLI tool that automatically detects chapter boundaries in PDF documents and splits them into separate PDF files, preserving original formatting and metadata.

### 1.3 Target Users
- Researchers and academics who need to organize large PDF documents
- Students working with textbooks and reference materials
- Content creators who need to distribute chapters separately
- Anyone dealing with multi-chapter PDF documents

### 1.4 Success Metrics
- Successfully split 90%+ of common PDF book formats
- Processing time under 30 seconds for typical 300-page documents
- User satisfaction with automatic chapter detection accuracy

## 2. Core Features

### 2.1 MVP Features (Phase 1)

#### 2.1.1 Basic Chapter Detection
- **Text Pattern Matching**: Detect chapters using configurable regex patterns
  - Default patterns: "Chapter \d+", "제\d+장", "CHAPTER [IVXLC]+"
  - Custom pattern support via CLI option
- **Simple CLI Interface**: Basic command-line interface with essential options
- **PDF Output**: Generate separate PDF files for each detected chapter

#### 2.1.2 CLI Interface
```bash
python pdf_splitter.py input.pdf [OPTIONS]
```

**Required Arguments:**
- `input_pdf`: Path to input PDF file

**Optional Arguments:**
- `--output-dir, -o`: Output directory (default: ./chapters)
- `--pattern, -p`: Custom regex pattern for chapter detection
- `--naming-scheme, -n`: Output file naming scheme (default: "chapter_{num}_{title}.pdf")
- `--preview`: Preview detected chapters without splitting
- `--verbose, -v`: Verbose output

#### 2.1.3 Output Management
- Create output directory if it doesn't exist
- Generate meaningful filenames based on chapter titles
- Handle filename conflicts with incremental numbering

### 2.2 Enhanced Features (Phase 2)

#### 2.2.1 Multiple Detection Methods
- **Bookmark Detection**: Extract chapter information from PDF bookmarks/outline
- **Font Analysis**: Detect chapters based on font size and style changes
- **Auto Detection**: Combine multiple methods with confidence scoring

#### 2.2.2 Interactive Mode
- Preview detected chapters with page numbers and titles
- Allow user to manually adjust chapter boundaries
- Confirm before processing

#### 2.2.3 Advanced CLI Options
```bash
--method [auto|text|bookmark|font|interactive]
--min-pages INT          # Minimum pages per chapter (default: 3)
--max-gap INT           # Maximum gap between chapters (default: 5)
--confidence-threshold FLOAT  # Minimum confidence for auto-detection
```

### 2.3 Advanced Features (Phase 3)

#### 2.3.1 Smart Detection
- Machine learning-based pattern recognition
- Learn from user corrections in interactive mode
- Support for non-standard chapter numbering schemes

#### 2.3.2 Metadata Preservation
- Preserve original PDF metadata
- Add chapter-specific metadata to output files
- Generate chapter index/manifest file

#### 2.3.3 Batch Processing
- Process multiple PDF files in a single command
- Progress reporting for large files
- Resume interrupted operations

## 3. Technical Requirements

### 3.1 Core Dependencies
```
PyPDF2>=3.0.0          # PDF manipulation
pdfplumber>=0.9.0      # Text and layout analysis
click>=8.0.0           # CLI framework
regex>=2023.0.0        # Advanced pattern matching
PyMuPDF>=1.23.0        # Advanced PDF analysis (optional)
```

### 3.2 Project Structure
```
pdf_splitter/
├── __init__.py
├── main.py              # CLI entry point
├── core/
│   ├── __init__.py
│   ├── analyzer.py      # Chapter detection logic
│   ├── splitter.py      # PDF splitting functionality
│   ├── patterns.py      # Predefined chapter patterns
│   └── utils.py         # Utility functions
├── detectors/
│   ├── __init__.py
│   ├── text_detector.py    # Text-based detection
│   ├── bookmark_detector.py # Bookmark-based detection
│   └── font_detector.py    # Font-based detection
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py
│   ├── test_splitter.py
│   └── fixtures/        # Test PDF files
├── requirements.txt
├── setup.py
└── README.md
```

### 3.3 Core Classes and Methods

#### 3.3.1 ChapterAnalyzer
```python
class ChapterAnalyzer:
    def __init__(self, pdf_path: str)
    def detect_chapters(self, method: str = 'auto') -> List[Chapter]
    def get_confidence_score(self, chapters: List[Chapter]) -> float
    def preview_chapters(self) -> str
```

#### 3.3.2 PDFSplitter
```python
class PDFSplitter:
    def __init__(self, pdf_path: str, output_dir: str)
    def split_by_chapters(self, chapters: List[Chapter]) -> List[str]
    def generate_filename(self, chapter: Chapter, index: int) -> str
    def preserve_metadata(self, source_pdf: str, output_pdf: str)
```

#### 3.3.3 Chapter Data Model
```python
@dataclass
class Chapter:
    title: str
    start_page: int
    end_page: Optional[int]
    confidence: float
    detection_method: str
    metadata: Dict[str, Any]
```

### 3.4 Error Handling Requirements

#### 3.4.1 Input Validation
- Verify PDF file exists and is readable
- Check PDF is not password-protected or handle authentication
- Validate output directory permissions

#### 3.4.2 Processing Errors
- Handle corrupted or malformed PDF files
- Graceful handling of OCR-only (scanned) PDFs
- Memory management for large files (>100MB)

#### 3.4.3 User Feedback
- Clear error messages with suggested solutions
- Progress indicators for long operations
- Warnings for low-confidence detections

## 4. Performance Requirements

### 4.1 Speed Requirements
- Process typical 300-page PDF in under 30 seconds
- Memory usage should not exceed 500MB for files under 50MB
- Incremental processing for files larger than 100MB

### 4.2 Accuracy Requirements
- 90%+ accuracy on standard academic/technical books
- 95%+ accuracy when bookmarks are available
- Configurable confidence thresholds

### 4.3 Compatibility Requirements
- Support PDF versions 1.4-2.0
- Handle both text-based and scanned PDFs
- Cross-platform compatibility (Windows, macOS, Linux)

## 5. User Experience Requirements

### 5.1 CLI Design Principles
- Intuitive command structure following Unix conventions
- Sensible defaults requiring minimal configuration
- Clear help documentation and examples

### 5.2 Output Requirements
- Meaningful progress indicators
- Summary of operations performed
- Clear file naming conventions

### 5.3 Error Recovery
- Graceful handling of partial failures
- Option to retry failed operations
- Detailed logging for troubleshooting

## 6. Testing Requirements

### 6.1 Unit Tests
- Test each detection method independently
- Test PDF splitting functionality
- Test utility functions and error handling

### 6.2 Integration Tests
- End-to-end CLI testing
- Test with various PDF formats and structures
- Performance testing with large files

### 6.3 Test Data
- Sample PDFs with different chapter formats
- Edge cases: no chapters, single chapter, irregular numbering
- Different languages and character sets

## 7. Documentation Requirements

### 7.1 User Documentation
- Installation instructions
- Usage examples with common scenarios
- Troubleshooting guide

### 7.2 Developer Documentation
- Code architecture overview
- Adding new detection methods
- Contributing guidelines

## 8. Deployment and Distribution

### 8.1 Installation Methods
- PyPI package distribution
- Direct installation from source
- Optional: Standalone executable

### 8.2 Version Management
- Semantic versioning (MAJOR.MINOR.PATCH)
- Changelog maintenance
- Backward compatibility policy

## 9. Future Considerations

### 9.1 Potential Enhancements
- Web interface for non-technical users
- Integration with document management systems
- Support for other document formats (DOCX, EPUB)

### 9.2 Extensibility
- Plugin system for custom detection methods
- Configuration file support
- API for programmatic use

## 10. Success Criteria

### 10.1 MVP Success
- ✅ Successfully detect and split chapters in 80% of test cases
- ✅ Handle common PDF formats without errors
- ✅ Intuitive CLI interface with clear documentation

### 10.2 Full Feature Success
- ✅ 90%+ accuracy across diverse PDF types
- ✅ Processing time under performance requirements
- ✅ Positive user feedback and adoption
- ✅ Comprehensive test coverage (>90%)

---

## Implementation Notes for Claude Code

This PRD provides a comprehensive roadmap for building a robust PDF chapter splitting tool. Start with the MVP features and incrementally add enhanced functionality. Focus on solid error handling and user experience throughout development.

The modular architecture allows for easy testing and future enhancements. Pay special attention to the various PDF formats and edge cases that users might encounter in real-world scenarios.