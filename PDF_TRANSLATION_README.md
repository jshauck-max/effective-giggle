# PDF Spanish to English Translator

A powerful Python tool for translating large Spanish PDF documents to English using Claude API. **Adds English translations directly to PDF margins** or exports to text files. Designed to handle bulk translation of documents with hundreds of pages efficiently.

## Features

- **📝 Margin Annotations**: Adds English translations directly to PDF margins (NEW!)
- **📄 PDF Output**: Creates a new PDF with original content + translations
- **📊 Bulk Translation**: Handles PDFs with 500+ pages
- **🎯 Flexible Layout**: Choose left or right margin for translations
- **📝 Text Export**: Optional text-only output mode
- **⚡ Progress Tracking**: Real-time progress updates with ETA
- **💰 Cost Efficient**: Uses Claude 3.5 Haiku model for optimal cost/quality balance
- **🛡️ Error Handling**: Robust error handling and recovery

## Prerequisites

1. **Python 3.8+**
2. **Claude API Key** - Get one from [Anthropic Console](https://console.anthropic.com/settings/keys)

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `pymupdf` - PDF manipulation and annotation
- `pypdf` - PDF text extraction (fallback)
- `anthropic` - Claude API client
- `python-dotenv` - Environment variable management

### 2. Set Up API Key

Create a `.env` file in the project directory:

```bash
cp .env.example .env
```

Edit `.env` and add your Claude API key:

```
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

Alternatively, you can pass the API key directly via command line (see usage below).

## Usage

### Mode 1: Add Translations to PDF Margins (Default)

This is the **primary mode** - it creates a new PDF with English translations added to the margins.

#### Basic Usage - Right Margin (Default)

```bash
python translate_pdf.py spanish_messages.pdf
```

This creates `spanish_messages_translated.pdf` with translations in the **right margin**.

#### Left Margin

```bash
python translate_pdf.py spanish_messages.pdf --margin left
```

#### Custom Output Path

```bash
python translate_pdf.py spanish_messages.pdf -o output_with_translations.pdf
```

### Mode 2: Export to Text File

If you prefer plain text output instead of PDF annotations:

```bash
python translate_pdf.py spanish_messages.pdf --text-only
```

This creates `spanish_messages_translated_english.txt`.

### Complete Examples

```bash
# 500-page PDF with right margin translations
python translate_pdf.py large_document.pdf

# Left margin with custom output name
python translate_pdf.py messages.pdf --margin left -o translated_messages.pdf

# Text-only mode with custom output
python translate_pdf.py document.pdf --text-only -o english_translation.txt
```

## Command Line Options

```
positional arguments:
  pdf_file              Path to the Spanish PDF file to translate

optional arguments:
  -h, --help            Show help message and exit
  -o OUTPUT, --output OUTPUT
                        Output file path (default: auto-generated)
  --margin {left,right}
                        Margin position for translations (default: right)
  --text-only           Output to text file instead of PDF margins
  -b BATCH_SIZE, --batch-size BATCH_SIZE
                        Pages per batch (default: 1, only for --text-only)
  --api-key API_KEY     Claude API key (defaults to ANTHROPIC_API_KEY env var)
```

## Output Examples

### PDF with Margin Annotations

When using the default mode, you'll get a PDF that looks like this:

```
┌─────────────────────────────────────────────┬──────────────────┐
│                                             │ [English Trans]  │
│  [Original Spanish Text Messages]          │                  │
│                                             │ To: Compañía     │
│  Solo para dejarle saber la primera casa   │ Recomendacion    │
│  de hoy limpie 2 baños y medio...          │ Mateo           │
│                                             │                  │
│                                             │ Just to let you  │
│                                             │ know the first   │
│                                             │ house today I    │
│                                             │ cleaned 2.5      │
│                                             │ bathrooms...     │
│                                             │                  │
└─────────────────────────────────────────────┴──────────────────┘
```

- Original content remains untouched
- Translations appear in a **light blue background** box
- Small, readable font (8pt) fits in standard margins
- Automatic text wrapping for long translations

### Text File Output

When using `--text-only` mode:

```
================================================================================
PAGE 1
================================================================================

New message
To: Company Recommendation Mateo
Text message - SMS
nov 29, 2022, 6:31 p.m.

Just to let you know the first house today I cleaned 2 and a half bathrooms...

================================================================================
PAGE 2
================================================================================

[Continued translation...]
```

## Performance & Cost Estimates

### Processing Time

For a **500-page PDF** with margin annotations:
- **Estimated time**: 2.5-3.5 hours (processes one page at a time for accuracy)
- Includes API calls, text extraction, and PDF modification
- Actual time depends on page complexity and API response times

For **text-only mode** with batch processing:
- **Batch size 10**: ~25-35 minutes
- **Batch size 5**: ~45-60 minutes

### API Costs (Approximate)

Using Claude 3.5 Haiku model:
- **Input**: $1.00 per 1M tokens
- **Output**: $5.00 per 1M tokens

For a typical 500-page document:
- **Estimated cost**: $8-20 USD
- Varies based on text density per page

## How It Works

### Margin Annotation Mode

1. **Open PDF**: Uses PyMuPDF to open the PDF file
2. **Extract Text**: Extracts text from each page
3. **Translate**: Sends text to Claude 3.5 Haiku
4. **Add Margins**:
   - Creates a light blue background box in the margin
   - Adds translated text with automatic word wrapping
   - Uses 8pt Helvetica font for clarity
5. **Save**: Outputs new PDF with annotations

### Text-Only Mode

1. **Extract All Pages**: Reads all pages from PDF
2. **Batch Translation**: Groups pages for efficient API usage
3. **Format Output**: Creates formatted text file with page markers
4. **Save**: Outputs to .txt file

## Technical Details

### Margin Layout

- **Width**: 150px
- **Font**: Helvetica, 8pt
- **Background**: Light blue (RGB: 230, 242, 255)
- **Position**: Configurable (left or right)
- **Text wrapping**: Automatic word wrap
- **Overflow handling**: Truncates if margin space is insufficient

### Model Selection

Uses **Claude 3.5 Haiku** which provides:
- Excellent translation quality for Spanish ↔ English
- Fast processing with good accuracy
- Cost-effective pricing ($1.00/1M input tokens)
- Large context window (200K tokens)

## Troubleshooting

### Error: "Claude API key not found"

**Solution**: Set the `ANTHROPIC_API_KEY` in your `.env` file or pass via `--api-key`.

### Error: "No text extracted from PDF"

**Solution**: The PDF might be scanned images. This tool requires text-based PDFs. For scanned PDFs, you'll need OCR preprocessing (tesseract, Adobe Acrobat, etc.).

### Margins look cut off or text is missing

**Solution**: Some pages have limited margin space. The tool will fit as much as possible. For very long translations, consider:
1. Using `--text-only` mode for full translations
2. Processing pages individually with more margin space
3. Reducing the content per page before translation

### Rate Limit Errors

**Solution**: The script includes automatic 0.3s delays between pages. If you still hit limits:
1. Check your Anthropic account tier and limits
2. Wait a few minutes and retry
3. Upgrade your Anthropic account tier

### Translation quality issues

**Solution**:
1. Ensure source text is Spanish (tool optimized for ES→EN)
2. Check if PDF text extraction is accurate (some PDFs have encoding issues)
3. Try regenerating with a different random seed (run again)

## Example Session

```bash
$ python translate_pdf.py spanish_messages.pdf

📄 Opening PDF: spanish_messages.pdf
📊 Total pages: 500

🌐 Starting translation with margin annotations...
   Margin position: right
🔄 Translating page 1/500...
   Progress: 1/500 (0.2%) - ETA: 165.0 min
🔄 Translating page 2/500...
   Progress: 2/500 (0.4%) - ETA: 164.5 min
...
🔄 Translating page 500/500...
   Progress: 500/500 (100.0%) - ETA: 0.0 min

💾 Saving annotated PDF to: spanish_messages_translated.pdf

✅ Translation complete!
   Total time: 162.34 minutes
   Pages translated: 500
   Output file: spanish_messages_translated.pdf

🎉 Success! Annotated PDF saved to: spanish_messages_translated.pdf
```

## Advanced Usage

### Programmatic Usage

You can use the translator in your Python code:

```python
from translate_pdf import PDFTranslator

# Initialize translator
translator = PDFTranslator()

# Add translations to PDF margins
output_pdf = translator.translate_pdf_with_margins(
    pdf_path="spanish_doc.pdf",
    output_path="translated_doc.pdf",
    margin_position="right"
)

# Or export to text file
output_txt = translator.translate_pdf_to_text(
    pdf_path="spanish_doc.pdf",
    output_path="translated.txt"
)

print(f"Done! Output: {output_pdf}")
```

### Processing Sections of Large PDFs

For very large PDFs (1000+ pages), consider splitting first:

```bash
# Split PDF into 100-page chunks (use pdftk, PyPDF2, etc.)
# Then process each chunk
python translate_pdf.py chunk_1.pdf -o chunk_1_translated.pdf
python translate_pdf.py chunk_2.pdf -o chunk_2_translated.pdf
# Merge translated PDFs
```

## Comparison: Margin Mode vs Text-Only Mode

| Feature | Margin Mode | Text-Only Mode |
|---------|-------------|----------------|
| Output format | PDF | Text file (.txt) |
| Original content | Preserved | Not included |
| Processing speed | Slower (page by page) | Faster (batch processing) |
| Best for | Side-by-side reading | Full text analysis |
| File size | Larger | Smaller |
| Layout preservation | Yes | No |

## Limitations

1. **Text-based PDFs only**: Scanned PDFs require OCR preprocessing
2. **Margin space**: Limited by page margins (150px width)
3. **Long text**: Very long pages may not fit entirely in margins
4. **Layout complexity**: Complex layouts (tables, multi-column) work best with text-only mode
5. **Images**: Text in images won't be translated
6. **Right-to-left text**: Optimized for left-to-right languages

## Support

For issues or questions:
1. Check troubleshooting section above
2. Ensure your Claude API key is valid and has sufficient credits
3. Verify the PDF is text-based (not scanned images)
4. Test with a small PDF (5-10 pages) first

## License

This tool is provided as-is for translation purposes.
