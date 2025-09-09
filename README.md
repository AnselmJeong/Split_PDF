# PDF Chapter Splitter

A tool for splitting PDF files by chapters using automatic chapter detection.

## Features

- **Automatic Chapter Detection**: Uses pattern recognition to identify chapters in Korean and English
- **Multiple Pattern Support**: Detects various chapter formats (Chapter 1, 1장, Section 1, etc.)
- **Preview Mode**: Preview detected chapters before splitting
- **Smart Filename Generation**: Creates descriptive filenames for split chapters
- **Command Line Interface**: Easy-to-use CLI with multiple options

## Installation

### Requirements
- Python 3.13+
- uv (recommended) or pip

### Install with uv
```bash
# Clone the repository
git clone <your-repo-url>
cd Split_PDF

# Install dependencies
uv sync
```

### Install with pip
```bash
# Clone the repository
git clone <your-repo-url>
cd Split_PDF

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
```

## Usage

### Basic Usage
```bash
# Split a PDF file
pdf-chapter-splitter input.pdf

# Split with custom output directory
pdf-chapter-splitter input.pdf -o /path/to/output

# Preview chapters without splitting
pdf-chapter-splitter input.pdf --preview

# Verbose output
pdf-chapter-splitter input.pdf --verbose
```

### Command Line Options

- `INPUT_FILE`: Path to the PDF file to split (required)
- `-o, --output-dir`: Output directory for split files (default: same as input file)
- `-p, --preview`: Preview detected chapters without splitting
- `-v, --verbose`: Enable verbose output

### Examples

```bash
# Basic splitting
pdf-chapter-splitter textbook.pdf

# Preview chapters first
pdf-chapter-splitter textbook.pdf --preview

# Split with custom output directory
pdf-chapter-splitter textbook.pdf -o ./chapters

# Verbose mode to see detailed progress
pdf-chapter-splitter textbook.pdf --verbose
```

## Supported Chapter Patterns

The tool automatically detects various chapter patterns including:

### Korean Patterns
- `1장 제목` (Chapter 1 Title)
- `1절 제목` (Section 1 Title)  
- `1부 제목` (Part 1 Title)

### English Patterns
- `Chapter 1: Title`
- `CHAPTER 1 Title`
- `Section 1: Title`
- `Part 1: Title`

### Generic Patterns
- `1. Title`
- `I. Title` (Roman numerals)

## Output

The tool creates separate PDF files for each detected chapter with descriptive filenames:
```
original_filename_Chapter01_Introduction.pdf
original_filename_Chapter02_Background_and_Theory.pdf
original_filename_Chapter03_Methodology.pdf
...
```

## Testing

Run the test suite:
```bash
# With uv
uv run pytest

# With pip
pytest
```

## Development

### Project Structure
```
src/pdf_chapter_splitter/
   __init__.py
   cli/
      __init__.py
      main.py          # CLI interface
   core/
       __init__.py
       models.py        # Chapter data model
       patterns.py      # Pattern detection
       analyzer.py      # PDF analysis
       splitter.py      # PDF splitting logic

tests/
   __init__.py
   test_models.py
   test_patterns.py
```

### Adding New Chapter Patterns

To add new chapter detection patterns, edit `src/pdf_chapter_splitter/core/patterns.py` and add regex patterns to the `patterns` list in `ChapterPatternDetector.__init__()`.

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request