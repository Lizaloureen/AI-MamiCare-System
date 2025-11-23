# Local Documentation Files

This directory contains manually curated maternal health content from sources that block web scraping.

## File Naming Convention

```
{id}___{title}.{extension}
```

Examples:
- `unicef_pregnancy___UNICEF_Pregnancy_Guide.pdf`
- `tommys_mental_health___Tommys_Mental_Health_Pregnancy.html`
- `llli_breastfeeding___LaLeche_Breastfeeding_Basics.txt`

## Supported Formats

- `.pdf` - PDF documents (requires PyPDF2 package)
- `.html`, `.htm` - HTML files (cleaned automatically)
- `.txt` - Plain text files
- `.md` - Markdown files

## Recommended Sources for Manual Snapshots

These sources often block automated scraping and should be saved manually:

### UNICEF (403 Forbidden)
- https://www.unicef.org/parenting/pregnancy
- https://www.unicef.org/parenting/baby/caring-for-yourself-after-birth
- https://www.unicef.org/parenting/baby/newborn-care-essentials
- https://www.unicef.org/parenting/food-nutrition/breastfeeding

### Tommy's (UK Charity, blocks scrapers)
- https://www.tommys.org/pregnancy-information/mental-health
- https://www.tommys.org/pregnancy-information/pregnancy-symptoms

### La Leche League (LLLI)
- https://www.llli.org/breastfeeding-info/

### SAMHSA
- https://www.samhsa.gov/maternal-mental-health

## How to Add a Document

1. **Download the page/PDF manually**
   - Save as HTML (File > Save Page As... > Webpage, Complete)
   - Or download PDF directly

2. **Name it using the convention**
   ```
   {source_id}___{descriptive_title}.{ext}
   ```

3. **Place in this directory**
   ```
   backend/app/rag/knowledge_base/local_docs/
   ```

4. **Rebuild the index**
   ```bash
   cd backend
   python scripts/build_maternal_index.py --refresh-external
   ```

## Priority Sources

Add these first if they're failing in the web scraper:

1. **UNICEF Pregnancy** (high-quality, blocks scrapers)
2. **Tommy's Mental Health** (UK-focused, excellent content)
3. **La Leche League Breastfeeding** (authoritative, often 403)
4. **SAMHSA Maternal Mental Health** (US govt, good PPD content)

## File Size Limits

- Keep files under 10MB each
- PDF files should be text-based (not scanned images)
- HTML files will be automatically cleaned of scripts/styles

## Verification

After adding files, check the logs during index build:
```
[local_docs] Loaded unicef_pregnancy (45231 chars) from unicef_pregnancy___UNICEF_Pregnancy_Guide.html
[local_docs] Total local docs loaded: 4
```

## Troubleshooting

**"Skipping - too short or empty"**
- File has less than 100 characters
- PDF might be image-based (needs OCR)
- HTML might have no content in `<body>`

**"Failed to extract PDF"**
- Install PyPDF2: `pip install PyPDF2`
- Check if PDF is password-protected

**"Failed to read"**
- Check file encoding (should be UTF-8)
- Check file permissions
