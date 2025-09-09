import pypdf
from typing import List, Optional
from pathlib import Path
import re

from .models import Chapter
from .analyzer import ChapterAnalyzer


class PDFSplitter:
    def __init__(self):
        self.analyzer = ChapterAnalyzer()
    
    def split_pdf(
        self, 
        input_path: Path, 
        output_dir: Path, 
        chapters: Optional[List[Chapter]] = None
    ) -> List[Path]:
        if chapters is None:
            chapters = self.analyzer.analyze_pdf(input_path)
        
        if not chapters:
            raise ValueError("No chapters found to split")
        
        # Ensure output directory exists
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_files = []
        
        try:
            with open(input_path, 'rb') as input_file:
                reader = pypdf.PdfReader(input_file)
                
                for i, chapter in enumerate(chapters, 1):
                    if chapter.end_page is None:
                        continue
                    
                    # Create output filename
                    filename = self._generate_filename(chapter, i, input_path)
                    output_path = output_dir / filename
                    
                    # Create new PDF with chapter pages
                    writer = pypdf.PdfWriter()
                    
                    # Add pages (pypdf uses 0-based indexing)
                    start_idx = chapter.start_page - 1
                    end_idx = chapter.end_page - 1
                    
                    for page_idx in range(start_idx, end_idx + 1):
                        if page_idx < len(reader.pages):
                            writer.add_page(reader.pages[page_idx])
                    
                    # Write the output file
                    with open(output_path, 'wb') as output_file:
                        writer.write(output_file)
                    
                    output_files.append(output_path)
        
        except Exception as e:
            raise Exception(f"Failed to split PDF: {str(e)}")
        
        return output_files
    
    def _generate_filename(self, chapter: Chapter, chapter_index: int, input_path: Path) -> str:
        # Start with the original filename without extension
        base_name = input_path.stem
        
        # Clean chapter title for filename
        clean_title = self._sanitize_filename(chapter.title)
        
        # Create filename: original_name_Chapter01_title.pdf
        filename = f"{base_name}_Chapter{chapter_index:02d}_{clean_title}.pdf"
        
        # Ensure filename isn't too long (max 255 characters)
        if len(filename) > 250:
            # Truncate the title part
            max_title_length = 250 - len(f"{base_name}_Chapter{chapter_index:02d}_.pdf")
            clean_title = clean_title[:max_title_length]
            filename = f"{base_name}_Chapter{chapter_index:02d}_{clean_title}.pdf"
        
        return filename
    
    def _sanitize_filename(self, title: str) -> str:
        # Remove or replace invalid characters for filenames
        title = re.sub(r'[<>:"/\\|?*]', '_', title)
        
        # Remove extra whitespace and replace with underscores
        title = re.sub(r'\s+', '_', title.strip())
        
        # Remove leading/trailing underscores
        title = title.strip('_')
        
        # Limit length
        if len(title) > 50:
            title = title[:47] + "..."
        
        return title or "Untitled"