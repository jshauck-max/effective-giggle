#!/usr/bin/env python3
"""
PDF Spanish to English Translator
Translates Spanish PDF documents to English using OpenAI's GPT API.
Handles large documents efficiently with batch processing.
"""

import os
import sys
import argparse
from pathlib import Path
from typing import List, Optional
import time
from pypdf import PdfReader
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class PDFTranslator:
    """Handles translation of PDF documents from Spanish to English."""

    def __init__(self, api_key: Optional[str] = None, batch_size: int = 10):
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

    def extract_text_from_pdf(self, pdf_path: str) -> List[str]:
        """
        Extract text from all pages of a PDF.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            List of text content from each page
        """
        print(f"📄 Reading PDF: {pdf_path}")
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)
        print(f"📊 Total pages: {total_pages}")

        pages_text = []
        for i, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            pages_text.append(text)
            if i % 50 == 0:
                print(f"   Extracted {i}/{total_pages} pages...")

        print(f"✅ Extraction complete: {total_pages} pages")
        return pages_text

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
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Using mini for cost efficiency
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a professional translator. Translate the following text from {source_lang} to {target_lang}. Preserve formatting, line breaks, and structure. Only return the translation, no explanations."
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                temperature=0.3  # Lower temperature for more consistent translations
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"⚠️  Translation error: {str(e)}")
            return f"[Translation Error: {str(e)}]"

    def translate_batch(self, pages: List[str], start_idx: int) -> List[str]:
        """
        Translate a batch of pages.

        Args:
            pages: List of page texts to translate
            start_idx: Starting page number for display

        Returns:
            List of translated page texts
        """
        # Combine pages with page markers
        combined_text = ""
        for i, page_text in enumerate(pages):
            page_num = start_idx + i
            combined_text += f"\n\n--- PAGE {page_num} ---\n\n{page_text}"

        print(f"🔄 Translating pages {start_idx} to {start_idx + len(pages) - 1}...")
        translated = self.translate_text(combined_text)

        # Split back into pages
        translated_pages = []
        parts = translated.split("--- PAGE ")

        for part in parts[1:]:  # Skip first empty part
            # Remove page number line and get content
            content = part.split("---", 1)[1].strip() if "---" in part else part.strip()
            translated_pages.append(content)

        # If splitting failed, return as single chunks
        if len(translated_pages) != len(pages):
            print(f"⚠️  Warning: Page split mismatch, using fallback method")
            # Fallback: divide translated text equally
            avg_length = len(translated) // len(pages)
            translated_pages = [translated[i:i+avg_length] for i in range(0, len(translated), avg_length)][:len(pages)]

        return translated_pages

    def translate_pdf(self, pdf_path: str, output_path: Optional[str] = None, batch_size: Optional[int] = None) -> str:
        """
        Translate entire PDF from Spanish to English.

        Args:
            pdf_path: Path to input PDF
            output_path: Path to output text file (optional)
            batch_size: Override default batch size

        Returns:
            Path to output file
        """
        # Extract text from PDF
        pages_text = self.extract_text_from_pdf(pdf_path)

        if not pages_text:
            raise ValueError("No text extracted from PDF")

        # Determine output path
        if output_path is None:
            pdf_name = Path(pdf_path).stem
            output_path = f"{pdf_name}_translated_english.txt"

        # Use custom batch size if provided
        batch_size = batch_size or self.batch_size

        # Translate in batches
        print(f"\n🌐 Starting translation (batch size: {batch_size})...")
        translated_pages = []
        total_pages = len(pages_text)

        start_time = time.time()

        for i in range(0, total_pages, batch_size):
            batch = pages_text[i:i + batch_size]
            batch_translated = self.translate_batch(batch, i + 1)
            translated_pages.extend(batch_translated)

            # Progress update
            progress = min(i + batch_size, total_pages)
            elapsed = time.time() - start_time
            pages_per_sec = progress / elapsed if elapsed > 0 else 0
            eta = (total_pages - progress) / pages_per_sec if pages_per_sec > 0 else 0

            print(f"   Progress: {progress}/{total_pages} pages ({progress/total_pages*100:.1f}%) - ETA: {eta/60:.1f} min")

            # Small delay to avoid rate limits
            if i + batch_size < total_pages:
                time.sleep(0.5)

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
  python translate_pdf.py document.pdf
  python translate_pdf.py document.pdf -o output.txt
  python translate_pdf.py document.pdf --batch-size 5
  python translate_pdf.py document.pdf -o translated.txt --batch-size 20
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
        help='Output file path (default: <input_name>_translated_english.txt)'
    )

    parser.add_argument(
        '-b', '--batch-size',
        type=int,
        default=10,
        help='Number of pages to translate per API call (default: 10)'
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
        # Create translator and process
        translator = PDFTranslator(api_key=args.api_key, batch_size=args.batch_size)
        output_file = translator.translate_pdf(args.pdf_file, args.output, args.batch_size)

        print(f"\n🎉 Success! Translated document saved to: {output_file}")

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
