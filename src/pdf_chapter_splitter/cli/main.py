import click
from pathlib import Path
from typing import Optional

from ..core.analyzer import ChapterAnalyzer
from ..core.splitter import PDFSplitter


@click.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--output-dir",
    "-o",
    type=click.Path(path_type=Path),
    help="Output directory for split files (default: same as input file)",
)
@click.option("--preview", "-p", is_flag=True, help="Preview detected chapters without splitting")
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output")
def main(input_file: Path, output_dir: Optional[Path], preview: bool, verbose: bool):
    """Split a PDF file by chapters using automatic chapter detection.

    INPUT_FILE: Path to the PDF file to split
    """

    if verbose:
        click.echo(f"Processing: {input_file}")

    # Validate input file
    if not input_file.suffix.lower() == ".pdf":
        click.echo("Error: Input file must be a PDF", err=True)
        raise click.Abort()

    # Set default output directory
    if output_dir is None:
        # Create directory name from book filename, limited to 50 characters
        book_name = input_file.stem
        if len(book_name) > 50:
            book_name = book_name[:47] + "..."
        output_dir = input_file.parent / book_name

    try:
        analyzer = ChapterAnalyzer()

        if preview:
            # Preview mode
            preview_text = analyzer.preview_chapters(input_file)
            click.echo(preview_text)
            return

        # Split the PDF
        if verbose:
            click.echo("Analyzing PDF for chapters...")

        chapters = analyzer.analyze_pdf(input_file)

        if not chapters:
            click.echo("No chapters detected in the PDF.", err=True)
            return

        if verbose:
            click.echo(f"Found {len(chapters)} chapters")
            for i, chapter in enumerate(chapters, 1):
                click.echo(f"  {i}. {chapter}")

        splitter = PDFSplitter()

        if verbose:
            click.echo(f"Splitting PDF into {len(chapters)} files...")

        output_files = splitter.split_pdf(input_file, output_dir, chapters)

        click.echo(f"Successfully split PDF into {len(output_files)} files:")
        for output_file in output_files:
            click.echo(f"  - {output_file}")

        click.echo(f"Output directory: {output_dir}")

    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        raise click.Abort()


if __name__ == "__main__":
    main()
