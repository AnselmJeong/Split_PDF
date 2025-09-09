# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python CLI tool for automatically detecting chapter boundaries in PDF documents and splitting them into separate files. The tool uses pattern recognition to identify chapters in both Korean and English texts.

## Development Commands

### Environment Setup
```bash
# Install dependencies (preferred)
uv sync

# Alternative with pip
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

### Running the Application
```bash
# Direct CLI usage
pdf-chapter-splitter input.pdf

# Development mode (from project root)
uv run python -m pdf_chapter_splitter.cli.main input.pdf

# With options
pdf-chapter-splitter input.pdf --preview --verbose -o ./output
```

### Testing
```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_patterns.py

# Run with verbose output
uv run pytest -v
```

### Code Quality
```bash
# The project uses uv for dependency management
uv lock  # Update lock file
uv sync  # Install/update dependencies
```

## Architecture Overview

### Core Components
- **CLI Layer** (`src/pdf_chapter_splitter/cli/`): Click-based command-line interface
- **Core Logic** (`src/pdf_chapter_splitter/core/`): Main business logic for analysis and splitting
- **Data Models** (`src/pdf_chapter_splitter/core/models.py`): Chapter data structure

### Key Classes
- `ChapterAnalyzer`: Analyzes PDFs and detects chapter boundaries using pattern matching
- `PDFSplitter`: Handles the actual PDF splitting logic
- `Chapter`: Data model representing a chapter with title, page range, and metadata
- `ChapterPatternDetector`: Manages regex patterns for detecting chapters in multiple languages

### Pattern Detection Strategy
The tool uses regex patterns to detect various chapter formats:
- Korean: `1장 제목`, `1절 제목`, `1부 제목`
- English: `Chapter 1: Title`, `CHAPTER 1 Title`, `Section 1: Title`
- Generic: `1. Title`, `I. Title` (Roman numerals)

### Project Structure
```
src/pdf_chapter_splitter/
   cli/main.py          # CLI entry point and command handling
   core/
      models.py         # Chapter data model
      patterns.py       # Pattern detection logic
      analyzer.py       # PDF analysis and chapter detection
      splitter.py       # PDF splitting functionality
```

## Development Notes

### Adding New Chapter Patterns
Extend the patterns in `ChapterPatternDetector.__init__()` in `patterns.py`. Each pattern should include regex for both Korean and English variations.

### Error Handling
The application uses Click's error handling with `click.echo(err=True)` and `click.Abort()` for user-facing errors. All exceptions should provide clear, actionable error messages.

### Dependencies
- `click`: CLI framework
- `pypdf`: PDF manipulation
- `pdfplumber`: Text and layout analysis from PDFs
- `regex`: Advanced pattern matching (supports Unicode better than `re`)

### Testing Strategy
Tests are organized by component:
- `test_models.py`: Chapter data model tests
- `test_patterns.py`: Pattern detection tests
- Individual test files for each core module

The project includes sample PDF files for integration testing located in test fixtures.