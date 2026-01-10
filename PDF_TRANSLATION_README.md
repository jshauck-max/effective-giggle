# PDF Spanish to English Translator

A powerful Python tool for translating large Spanish PDF documents to English using OpenAI's GPT API. Designed to handle bulk translation of documents with hundreds of pages efficiently.

## Features

- **Bulk Translation**: Handles PDFs with 500+ pages
- **Batch Processing**: Processes multiple pages per API call for efficiency
- **Progress Tracking**: Real-time progress updates with ETA
- **Cost Efficient**: Uses GPT-4o-mini model for optimal cost/quality balance
- **Error Handling**: Robust error handling and recovery
- **Preserve Structure**: Maintains document formatting and page structure

## Prerequisites

1. **Python 3.8+**
2. **OpenAI API Key** - Get one from [OpenAI Platform](https://platform.openai.com/api-keys)

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Key

Create a `.env` file in the project directory:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-api-key-here
```

Alternatively, you can pass the API key directly via command line (see usage below).

## Usage

### Basic Usage

Translate a Spanish PDF to English:

```bash
python translate_pdf.py your_document.pdf
```

This will create a file named `your_document_translated_english.txt` in the same directory.

### Specify Output File

```bash
python translate_pdf.py spanish_doc.pdf -o english_translation.txt
```

### Adjust Batch Size

For faster processing (but higher API costs per call):

```bash
python translate_pdf.py document.pdf --batch-size 20
```

For more conservative processing (slower but more granular):

```bash
python translate_pdf.py document.pdf --batch-size 5
```

**Recommended batch sizes:**
- **Small PDFs (< 50 pages)**: 10-20 pages per batch
- **Medium PDFs (50-200 pages)**: 10 pages per batch (default)
- **Large PDFs (200-500 pages)**: 5-10 pages per batch
- **Very large PDFs (500+ pages)**: 5 pages per batch

### Pass API Key via Command Line

```bash
python translate_pdf.py document.pdf --api-key sk-your-api-key-here
```

### Complete Example

```bash
python translate_pdf.py my_500_page_spanish_book.pdf \
  -o english_translation.txt \
  --batch-size 10
```

## Command Line Options

```
positional arguments:
  pdf_file              Path to the Spanish PDF file to translate

optional arguments:
  -h, --help            Show help message and exit
  -o OUTPUT, --output OUTPUT
                        Output file path (default: <input_name>_translated_english.txt)
  -b BATCH_SIZE, --batch-size BATCH_SIZE
                        Number of pages to translate per API call (default: 10)
  --api-key API_KEY     OpenAI API key (defaults to OPENAI_API_KEY env var)
```

## Output Format

The translated text is saved as a plain text file with the following structure:

```
================================================================================
PAGE 1
================================================================================

[Translated content from page 1]


================================================================================
PAGE 2
================================================================================

[Translated content from page 2]

...
```

## Performance & Cost Estimates

### Processing Time

For a **500-page PDF**:
- **Batch size 10**: ~25-35 minutes
- **Batch size 5**: ~45-60 minutes
- **Batch size 20**: ~15-20 minutes

*Actual time depends on page content length and API response times.*

### API Costs (Approximate)

Using GPT-4o-mini model:
- **Input**: $0.150 per 1M tokens
- **Output**: $0.600 per 1M tokens

For a typical 500-page document (avg 500 words/page):
- **Estimated cost**: $3-8 USD
- Varies based on text density and language complexity

## Technical Details

### How It Works

1. **Text Extraction**: Uses `pypdf` library to extract text from each page
2. **Batch Grouping**: Groups pages into batches (default: 10 pages)
3. **Translation**: Sends each batch to OpenAI's GPT-4o-mini for translation
4. **Assembly**: Combines translated pages and saves to output file
5. **Progress Tracking**: Shows real-time progress with ETA

### Model Selection

The script uses **GPT-4o-mini** which provides:
- Excellent translation quality
- Lower cost than GPT-4o
- Faster processing than larger models
- Good context window (128K tokens)

## Troubleshooting

### Error: "OpenAI API key not found"

**Solution**: Make sure you've set the `OPENAI_API_KEY` environment variable in your `.env` file or pass it via `--api-key`.

### Error: "No text extracted from PDF"

**Solution**: The PDF might be scanned images rather than text. This tool requires text-based PDFs. For scanned PDFs, you'll need OCR preprocessing.

### Rate Limit Errors

**Solution**: The script includes automatic delays between batches. If you still hit rate limits:
1. Reduce batch size: `--batch-size 5`
2. Check your OpenAI account tier and rate limits
3. Wait a few minutes and retry

### Out of Memory Errors

**Solution**: For very large PDFs (1000+ pages):
1. Reduce batch size: `--batch-size 3`
2. Process the PDF in sections (split the PDF first)

## Example Output

```
📄 Reading PDF: spanish_messages.pdf
📊 Total pages: 500
   Extracted 50/500 pages...
   Extracted 100/500 pages...
   ...
✅ Extraction complete: 500 pages

🌐 Starting translation (batch size: 10)...
🔄 Translating pages 1 to 10...
   Progress: 10/500 pages (2.0%) - ETA: 32.5 min
🔄 Translating pages 11 to 20...
   Progress: 20/500 pages (4.0%) - ETA: 31.2 min
...

💾 Saving translated text to: spanish_messages_translated_english.txt

✅ Translation complete!
   Total time: 28.45 minutes
   Pages translated: 500
   Output file: spanish_messages_translated_english.txt

🎉 Success! Translated document saved to: spanish_messages_translated_english.txt
```

## Advanced Usage

### Processing Very Large Documents

For documents over 500 pages, consider:

1. **Monitor progress**: The script shows ETA - you can stop and resume if needed
2. **Split processing**: Break the PDF into smaller chunks if memory is an issue
3. **Lower batch size**: Use `--batch-size 3` or `--batch-size 5`

### Integration with Other Tools

You can use this script programmatically in your Python code:

```python
from translate_pdf import PDFTranslator

translator = PDFTranslator(batch_size=10)
output_file = translator.translate_pdf(
    pdf_path="document.pdf",
    output_path="translation.txt",
    batch_size=15
)
print(f"Translation saved to: {output_file}")
```

## Limitations

1. **Text-based PDFs only**: Scanned PDFs require OCR preprocessing
2. **Layout preservation**: Complex layouts (tables, multi-column) may not preserve perfectly
3. **Image text**: Text embedded in images won't be translated
4. **Special characters**: Some special formatting may be lost

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Ensure your OpenAI API key is valid and has credits
3. Verify the PDF is text-based (not scanned images)

## License

This tool is provided as-is for translation purposes.
