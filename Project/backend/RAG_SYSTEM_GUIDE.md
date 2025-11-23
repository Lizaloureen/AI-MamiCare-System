# RAG System - Complete Implementation Guide

## Overview

The MamiCare RAG (Retrieval-Augmented Generation) system provides contextual, evidence-based maternal health information from curated authoritative sources. This implementation includes 4 advanced features for production-grade quality.

## 🎯 Features

### Feature 1: Document Expansion
- **Local Documents**: Load files from `backend/app/data/knowledge_base/local_docs/`
  - Supports: `.txt`, `.html` files
  - Language inference from filename: `_en`, `_sw`, `_ki`
  
- **Manifest Sources**: 55+ curated URLs from WHO, UNICEF, CDC, NHS, etc.
  - Defined in `backend/app/rag/manifest.py`
  - Browser headers to avoid 403 errors
  - Smart caching with fallback
  
- **Extra Sources**: Optional URLs from `backend/app/data/extra_sources.txt`
  - Format: `id|url|language|category` or plain URLs
  - Backward compatible with plain URL format

### Feature 2: Quality Ranking
- **Domain Trust Scoring**: WHO/UNICEF/CDC/NHS sources get +0.4 quality boost
- **Origin Scoring**: Local files get +0.2 (trusted by organization)
- **Content Length**: Documents >2000 chars get +0.2
- **Category Bonus**: Core topics get +0.1
- **Quality Labels**: high (≥0.7), medium (≥0.4), low (<0.4)

### Feature 3: Document Classification
- **Topics**: anxiety, depression, breastfeeding, baby_health, danger_signs, nutrition, physical_health, mental_health, prenatal_care, labor_birth, baby_care
- **Stages**: pregnancy, postpartum, newborn, multi (applies to multiple stages)
- **Severity**: urgent (emergency keywords), warning (consult doctor), info (general)

### Feature 4: Embeddings Cache
- **SHA256 Hashing**: Avoid recomputing identical text chunks
- **Persistent Storage**: `backend/app/data/knowledge_base/cache/embeddings_cache.json`
- **Cache Metrics**: Logs hit/miss rates

## 📁 File Structure

```
backend/app/
├── rag/
│   ├── manifest.py          # 55+ curated source definitions
│   ├── classification.py    # Topic/stage/severity + quality scoring
│   ├── build_index.py       # FAISS index builder with all features
│   ├── search.py            # Multi-language search with filtering
│   └── test_build_index.py  # Test script
├── data/
│   ├── extra_sources.txt    # Optional extra URLs
│   └── knowledge_base/
│       ├── local_docs/      # Local .txt and .html files
│       ├── cache/           # URL and embeddings cache
│       │   ├── embeddings_cache.json
│       │   ├── {hash}.txt   # Text cache
│       │   └── {hash}.html  # Raw HTML cache
│       └── vector_store/
│           ├── knowledge_base_en.index
│           ├── knowledge_base_en_meta.json
│           ├── knowledge_base_sw.index
│           ├── knowledge_base_sw_meta.json
│           ├── knowledge_base_ki.index
│           └── knowledge_base_ki_meta.json
```

## 🚀 Building the Index

### Basic Build
```bash
cd C:\Users\ADMIN\Downloads\Project
python -m backend.app.rag.test_build_index
```

### Force Re-download (bypass cache)
```bash
python -m backend.app.rag.test_build_index --force-download
```

### Expected Output
```
========================================
BUILDING FAISS INDEX WITH ADVANCED FEATURES
========================================

[build_index] === STEP 1: Loading local documents ===
[build_index] loaded local document: postpartum_depression_en.txt (language: en)
[build_index] loaded 1 local documents from ...local_docs

[build_index] === STEP 2: Loading manifest sources ===
[build_index] loaded 55 sources from manifest (static + extra_sources.txt)
[build_index] using cached text for https://www.who.int/...
[build_index] downloaded and cached https://www.unicef.org/...
[build_index] manifest sources: 48 loaded, 7 failed

[build_index] === STEP 3: Classifying 49 source documents ===
[build_index] en: 1580 chunks (high: 890, medium: 520, low: 170)
[build_index] sw: 0 chunks (high: 0, medium: 0, low: 0)
[build_index] ki: 0 chunks (high: 0, medium: 0, low: 0)

[build_index] === Loading embedding model: sentence-transformers/all-MiniLM-L6-v2 ===
[build_index] === Building index for language: en ===
[build_index] embeddings cache: 1200 hits, 380 misses
[build_index] wrote en index with 1580 chunks to ...knowledge_base_en.index

========================================
INDEX BUILD COMPLETED SUCCESSFULLY!
========================================
```

## 🔍 Searching the Index

### Basic Search
```python
from backend.app.rag.search import query_knowledge_base

results = await query_knowledge_base(
    query="I feel anxious about my pregnancy",
    language="en",
    k=5
)
```

### Advanced Search with Filters
```python
results = await query_knowledge_base(
    query="How to deal with anxiety?",
    language="en",
    k=5,
    topic="anxiety",              # Filter by topic
    stage="pregnancy",            # Filter by pregnancy stage
    min_quality=0.7               # Only high-quality sources
)
```

### Multi-language Fallback
```python
# If Swahili index doesn't exist, automatically falls back to English
results = await query_knowledge_base(
    query="Ninasikia hofu kuhusu uja uzito wangu",
    language="sw",  # Falls back to "en" if sw not available
    k=5
)
```

## 📊 Metadata Structure

Each chunk in the index contains:

```json
{
  "id": "who_mental_health-5",
  "source": "who_mental_health",
  "content": "Postpartum depression affects 1 in 7 mothers...",
  "origin": "static_manifest",
  "url": "https://www.who.int/...",
  "category": "mental_health",
  "quality_score": 0.9,
  "quality_label": "high",
  "topic": ["depression", "postpartum", "mental_health"],
  "stage": "postpartum",
  "severity": "warning",
  "distance": 0.42
}
```

## 🔧 Configuration

### Add Local Documents
1. Create file in `backend/app/data/knowledge_base/local_docs/`
2. Use naming convention: `topic_language.txt`
   - Example: `breastfeeding_en.txt`, `anxiety_sw.txt`
3. Rebuild index

### Add Extra Sources
1. Edit `backend/app/data/extra_sources.txt`
2. Add URLs in either format:
   - Pipe-delimited: `my_article|https://example.com|en|anxiety`
   - Plain URL: `https://example.com/article`
3. Rebuild index

### Modify Manifest Sources
1. Edit `backend/app/rag/manifest.py`
2. Add to `SOURCE_MANIFEST` list:
```python
RagSource(
    id="new_source",
    url="https://example.com",
    title="New Source Title",
    topic="anxiety",
    language="en",
    category="mental_health",
    origin="static_manifest"
)
```
3. Rebuild index

## 🐛 Troubleshooting

### Issue: "No index available for language"
**Solution**: Build index first with `python -m backend.app.rag.test_build_index`

### Issue: Most sources failing with 403/404
**Solution**: Use `--force-download` to re-download with browser headers

### Issue: Cache too large
**Solution**: Delete `backend/app/data/knowledge_base/cache/` folder and rebuild

### Issue: Low quality scores for all documents
**Solution**: Check that domain is in `HIGH_TRUST_DOMAINS` list in `classification.py`

### Issue: No results for specific topic
**Solution**: Verify topic name matches keywords in `classification.py` TOPIC_KEYWORDS dict

## 📈 Performance Tips

1. **First Build**: ~5-10 minutes (downloads + embeddings)
2. **Subsequent Builds**: ~30-60 seconds (uses cache)
3. **Search Query**: ~50-100ms per query
4. **Cache Hit Rate**: Aim for >80% on subsequent builds

## 🔐 Quality Assurance

### High-Quality Source Domains
- who.int (World Health Organization)
- unicef.org (UNICEF)
- cdc.gov (CDC)
- nhs.uk (UK National Health Service)
- mayoclinic.org (Mayo Clinic)
- acog.org (American College of Obstetricians and Gynecologists)
- nih.gov (National Institutes of Health)

### Classification Accuracy
- Topic extraction: Keyword-based with 11 maternal health categories
- Stage detection: pregnancy/postpartum/newborn/multi
- Severity levels: urgent > warning > info

## 🌍 Multi-language Support

### Supported Languages
- **English (en)**: Primary language, most sources
- **Swahili (sw)**: Translation needed for sources
- **Gikuyu (ki)**: Translation needed for sources

### Adding Language Support
1. Translate documents and save with `_sw` or `_ki` suffix
2. Add to local_docs folder
3. Rebuild index to create language-specific FAISS indexes

## 🔄 Integration with Chat Service

### Crisis Bypass
HIGH_RISK messages skip RAG entirely and use safety-first responses.

### Contextual Follow-ups
After RAG response, ask 1-2 relevant follow-up questions:
```python
if category == "Support" and not is_high_risk:
    rag_results = await query_knowledge_base(query, language=language)
    response = build_natural_response(rag_results)
    followup = generate_contextual_followup(query, response, language)
```

## 📝 Maintenance

### Weekly
- Monitor cache size (should be <500MB)
- Check failed source count (should be <10%)

### Monthly
- Update manifest sources if URLs change
- Add new authoritative sources as discovered
- Review quality scores and adjust domain trust list

### Quarterly
- Rebuild with `--force-download` to refresh content
- Audit classification accuracy
- Update topic keywords based on user queries

## 🎯 Success Metrics

- **Source Success Rate**: >85% of manifest sources downloaded
- **Quality Distribution**: >50% high-quality chunks
- **Cache Hit Rate**: >80% on subsequent builds
- **Search Relevance**: Top 3 results relevant to query
- **Response Time**: <200ms for search queries
