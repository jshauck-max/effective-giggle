#!/usr/bin/env python3
"""
PDF Spanish to English Translator
Translates Spanish PDF documents to English using OpenAI's GPT API.
Adds translations to PDF margins or outputs to separate file.
"""

import os
import sys
import argparse
from pathlib import Path
from typing import List, Optional, Tuple
import time
import fitz  # PyMuPDF
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class PDFTranslator:
    """Handles translation of PDF documents from Spanish to English."""

    def __init__(self, api_key: Optional[str] = None, batch_size: int = 1):
        """
        Initialize the PDF translator.

        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            batch_size: Number of pages to translate in one API call
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY environment variable.")

        self.client = OpenAI(api_key=self.api_key)
        self.batch_size = batch_size

    def extract_text_from_page(self, page: fitz.Page) -> str:
        """
        Extract text from a PDF page.

        Args:
            page: PyMuPDF page object

        Returns:
            Extracted text content
        """
        return page.get_text()

    def translate_text(self, text: str, source_lang: str = "Spanish", target_lang: str = "English") -> str:
        """
        Translate text using OpenAI API.

        Args:
            text: Text to translate
            source_lang: Source language
            target_lang: Target language

        Returns:
            Translated text
        """
        if not text or not text.strip():
            return ""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a professional translator. Translate the following text from {source_lang} to {target_lang}. Keep the translation concise and clear. Only return the translation, no explanations."
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"⚠️  Translation error: {str(e)}")
            return f"[Translation Error]"

    def add_margin_text(self, page: fitz.Page, text: str, position: str = "right"):
        """
        Add translated text to the margin of a PDF page.

        Args:
            page: PyMuPDF page object
            text: Text to add to margin
            position: Margin position ('right' or 'left')
        """
        rect = page.rect

        # Define margin area
        margin_width = 150
        font_size = 8
        line_height = 10

        if position == "right":
            # Right margin
            text_rect = fitz.Rect(
                rect.width - margin_width - 10,
                20,
                rect.width - 10,
                rect.height - 20
            )
        else:
            # Left margin
            text_rect = fitz.Rect(
                10,
                20,
                margin_width,
                rect.height - 20
            )

        # Split text into lines that fit the margin width
        words = text.split()
        lines = []
        current_line = []

        for word in words:
            current_line.append(word)
            test_line = " ".join(current_line)
            # Estimate if line is too long (rough estimate: 1 char ≈ font_size/1.5 pixels)
            if len(test_line) * (font_size / 1.5) > margin_width - 20:
                if len(current_line) > 1:
                    current_line.pop()
                    lines.append(" ".join(current_line))
                    current_line = [word]
                else:
                    lines.append(test_line)
                    current_line = []

        if current_line:
            lines.append(" ".join(current_line))

        # Insert text into margin
        writer = fitz.TextWriter(page.rect)
        y_position = text_rect.y0

        for line in lines:
            if y_position + line_height > text_rect.y1:
                break  # Stop if we run out of margin space

            point = fitz.Point(text_rect.x0, y_position)
            writer.append(
                point,
                line,
                fontsize=font_size,
                fontname="helv"
            )
            y_position += line_height

        writer.write_text(page)

        # Add a light background to the margin for better readability
        page.draw_rect(
            text_rect,
            color=(0.9, 0.95, 1),  # Light blue background
            fill=(0.9, 0.95, 1),
            overlay=False
        )

        # Redraw the text on top of background
        writer = fitz.TextWriter(page.rect)
        y_position = text_rect.y0

        for line in lines:
            if y_position + line_height > text_rect.y1:
                break

            point = fitz.Point(text_rect.x0, y_position)
            writer.append(
                point,
                line,
                fontsize=font_size,
                fontname="helv",
                color=(0, 0, 0)
            )
            y_position += line_height

        writer.write_text(page)

    def translate_pdf_with_margins(
        self,
        pdf_path: str,
        output_path: Optional[str] = None,
        margin_position: str = "right",
        batch_size: Optional[int] = None
    ) -> str:
        """
        Translate PDF and add translations to margins.

        Args:
            pdf_path: Path to input PDF
            output_path: Path to output PDF (optional)
            margin_position: Where to place translations ('right' or 'left')
            batch_size: Override default batch size

        Returns:
            Path to output PDF file
        """
        print(f"📄 Opening PDF: {pdf_path}")
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        print(f"📊 Total pages: {total_pages}")

        # Determine output path
        if output_path is None:
            pdf_name = Path(pdf_path).stem
            output_path = f"{pdf_name}_translated.pdf"

        print(f"\n🌐 Starting translation with margin annotations...")
        print(f"   Margin position: {margin_position}")

        start_time = time.time()

        # Process each page
        for page_num in range(total_pages):
            page = doc[page_num]

            # Extract text
            text = self.extract_text_from_page(page)

            if not text.strip():
                print(f"   Page {page_num + 1}/{total_pages}: No text found, skipping")
                continue

            # Translate
            print(f"🔄 Translating page {page_num + 1}/{total_pages}...")
            translated_text = self.translate_text(text)

            # Add translation to margin
            self.add_margin_text(page, translated_text, margin_position)

            # Progress update
            elapsed = time.time() - start_time
            pages_per_sec = (page_num + 1) / elapsed if elapsed > 0 else 0
            eta = (total_pages - page_num - 1) / pages_per_sec if pages_per_sec > 0 else 0

            print(f"   Progress: {page_num + 1}/{total_pages} ({(page_num + 1)/total_pages*100:.1f}%) - ETA: {eta/60:.1f} min")

            # Small delay to avoid rate limits
            if page_num < total_pages - 1:
                time.sleep(0.3)

        # Save the modified PDF
        print(f"\n💾 Saving annotated PDF to: {output_path}")
        doc.save(output_path)
        doc.close()

        elapsed_total = time.time() - start_time
        print(f"\n✅ Translation complete!")
        print(f"   Total time: {elapsed_total/60:.2f} minutes")
        print(f"   Pages translated: {total_pages}")
        print(f"   Output file: {output_path}")

        return output_path

    def translate_pdf_to_text(
        self,
        pdf_path: str,
        output_path: Optional[str] = None,
        batch_size: Optional[int] = None
    ) -> str:
        """
        Translate PDF and save to text file.

        Args:
            pdf_path: Path to input PDF
            output_path: Path to output text file (optional)
            batch_size: Pages per batch for translation

        Returns:
            Path to output file
        """
        print(f"📄 Opening PDF: {pdf_path}")
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        print(f"📊 Total pages: {total_pages}")

        # Extract all text
        pages_text = []
        for page_num in range(total_pages):
            text = self.extract_text_from_page(doc[page_num])
            pages_text.append(text)
            if (page_num + 1) % 50 == 0:
                print(f"   Extracted {page_num + 1}/{total_pages} pages...")

        doc.close()
        print(f"✅ Extraction complete: {total_pages} pages")

        # Determine output path
        if output_path is None:
            pdf_name = Path(pdf_path).stem
            output_path = f"{pdf_name}_translated_english.txt"

        # Use custom batch size if provided
        batch_size = batch_size or self.batch_size
        if batch_size < 1:
            batch_size = 1

        # Translate pages
        print(f"\n🌐 Starting translation (batch size: {batch_size})...")
        translated_pages = []
        start_time = time.time()

        for i in range(0, total_pages, batch_size):
            batch_end = min(i + batch_size, total_pages)

            # Translate each page in batch individually for better control
            for page_idx in range(i, batch_end):
                page_text = pages_text[page_idx]
                print(f"🔄 Translating page {page_idx + 1}/{total_pages}...")

                translated = self.translate_text(page_text)
                translated_pages.append(translated)

                # Progress update
                progress = page_idx + 1
                elapsed = time.time() - start_time
                pages_per_sec = progress / elapsed if elapsed > 0 else 0
                eta = (total_pages - progress) / pages_per_sec if pages_per_sec > 0 else 0

                print(f"   Progress: {progress}/{total_pages} pages ({progress/total_pages*100:.1f}%) - ETA: {eta/60:.1f} min")

                # Small delay to avoid rate limits
                if page_idx < total_pages - 1:
                    time.sleep(0.3)

        # Save translated text
        print(f"\n💾 Saving translated text to: {output_path}")
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, page_text in enumerate(translated_pages, 1):
                f.write(f"\n{'='*80}\n")
                f.write(f"PAGE {i}\n")
                f.write(f"{'='*80}\n\n")
                f.write(page_text)
                f.write("\n\n")

        elapsed_total = time.time() - start_time
        print(f"\n✅ Translation complete!")
        print(f"   Total time: {elapsed_total/60:.2f} minutes")
        print(f"   Pages translated: {total_pages}")
        print(f"   Output file: {output_path}")

        return output_path


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Translate Spanish PDF documents to English using OpenAI API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Add translations to PDF margins (default: right margin)
  python translate_pdf.py document.pdf

  # Specify left margin
  python translate_pdf.py document.pdf --margin left

  # Output to text file instead
  python translate_pdf.py document.pdf --text-only

  # Custom output path
  python translate_pdf.py document.pdf -o translated.pdf
  python translate_pdf.py document.pdf --text-only -o translated.txt
        """
    )

    parser.add_argument(
        'pdf_file',
        type=str,
        help='Path to the Spanish PDF file to translate'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='Output file path (default: auto-generated based on mode)'
    )

    parser.add_argument(
        '--margin',
        type=str,
        choices=['left', 'right'],
        default='right',
        help='Margin position for translations (default: right)'
    )

    parser.add_argument(
        '--text-only',
        action='store_true',
        help='Output to text file instead of adding to PDF margins'
    )

    parser.add_argument(
        '-b', '--batch-size',
        type=int,
        default=1,
        help='Number of pages to translate per batch (default: 1, only used with --text-only)'
    )

    parser.add_argument(
        '--api-key',
        type=str,
        default=None,
        help='OpenAI API key (defaults to OPENAI_API_KEY env var)'
    )

    args = parser.parse_args()

    # Validate input file
    if not os.path.exists(args.pdf_file):
        print(f"❌ Error: File not found: {args.pdf_file}")
        sys.exit(1)

    if not args.pdf_file.lower().endswith('.pdf'):
        print(f"❌ Error: File must be a PDF: {args.pdf_file}")
        sys.exit(1)

    try:
        # Create translator
        translator = PDFTranslator(api_key=args.api_key, batch_size=args.batch_size)

        if args.text_only:
            # Text-only mode
            output_file = translator.translate_pdf_to_text(
                args.pdf_file,
                args.output,
                args.batch_size
            )
            print(f"\n🎉 Success! Translated text saved to: {output_file}")
        else:
            # Margin annotation mode (default)
            output_file = translator.translate_pdf_with_margins(
                args.pdf_file,
                args.output,
                args.margin,
                args.batch_size
            )
            print(f"\n🎉 Success! Annotated PDF saved to: {output_file}")

    except ValueError as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
