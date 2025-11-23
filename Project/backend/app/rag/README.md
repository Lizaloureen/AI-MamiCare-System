# Maternal Health Knowledge Base (RAG)

## Overview

MamiCare's RAG (Retrieval-Augmented Generation) system provides natural, knowledge-grounded responses using 55+ authoritative sources including WHO, UNICEF, CDC, NHS, UNFPA, and leading medical institutions.

## Key Features

✅ **Natural Responses**: Knowledge is subtly integrated into conversational replies, not verbose citations  
✅ **Authoritative Sources**: 55+ curated sources from trusted health organizations  
✅ **Crisis-Safe**: Crisis messages bypass RAG and use dedicated crisis templates  
✅ **Multilingual**: Works with English, Swahili, and Kinyarwanda queries  
✅ **Cached Downloads**: External content is cached to avoid repeated downloads  
✅ **Fast Retrieval**: FAISS vector search for instant knowledge lookup

## Architecture

```
app/rag/
├── manifest.py        # 55+ source definitions (WHO, UNICEF, CDC, etc.)
├── downloader.py      # Download & cache HTML content
├── index.py           # Chunk text & build FAISS index
└── search.py          # Query knowledge base
```

## Building the Index

### Automatic (on startup)
The backend automatically builds the index on first startup if it doesn't exist.

### Manual Build
```bash
cd backend
python scripts/build_maternal_index.py
```

This will:
1. Download content from 55+ sources
2. Extract and clean text
3. Chunk into searchable segments  
4. Generate embeddings (all-MiniLM-L6-v2)
5. Build FAISS index

**Time**: 5-10 minutes depending on network speed

## How It Works

### 1. User Query
```python
"I feel anxious about my pregnancy"
```

### 2. Knowledge Retrieval
System searches FAISS index for relevant chunks from WHO, CDC, NHS, etc.

### 3. Natural Integration
Knowledge is woven into empathetic response:

```
"It's really common to feel anxious during pregnancy. Many expecting mothers 
experience these feelings, and you're not alone in this. Gentle breathing 
exercises and talking about your concerns can help. Remember to reach out 
to your healthcare provider if the anxiety feels overwhelming."
```

**NOT**:
```
❌ "According to WHO (2021), anxiety during pregnancy affects 15-20% of women [1]. 
    CDC guidelines recommend cognitive behavioral therapy [2]..."
```

### 4. Metadata Tracking
```python
metadata = {
    "used_rag": True,
    "sources": ["WHO Maternal Mental Health", "CDC Pregnancy Overview"],
    "category": "Support",
    "risk_level": "LOW_RISK"
}
```

## Safety Integration

### Crisis Handling
```python
if risk_level == "HIGH_RISK" or is_crisis:
    # Use ONLY crisis template, NO RAG
    return get_crisis_template()
```

### RAG Usage
```python
# Only use RAG for:
- Support questions (anxiety, stress, emotions)
- Information requests (symptoms, care, nutrition)
- NOT for crisis situations
```

## Data Sources

### International Organizations
- WHO (World Health Organization) - 6 sources
- UNICEF - 5 sources  
- UNFPA - 3 sources
- CDC - 5 sources
- NHS - 6 sources

### Medical Institutions
- Mayo Clinic - 3 sources
- Cleveland Clinic - 2 sources
- ACOG - 3 sources
- March of Dimes - 3 sources

### Specialized Support
- Postpartum Support International - 2 sources
- La Leche League - 1 source
- MGH Center for Women's Mental Health - 1 source
- NIMH, SAMHSA, Tommy's, and others

**Total: 55+ authoritative sources**

## File Structure

### Cache Directories
```
app/rag/
├── cache/              # Raw HTML downloads (gitignored)
│   ├── who_anc_guidelines.html
│   ├── unicef_pregnancy_parenting.html
│   └── ...
├── texts/              # Extracted clean text (gitignored)
│   ├── who_anc_guidelines.txt
│   ├── unicef_pregnancy_parenting.txt
│   └── ...
└── maternal_knowledge_en.index  # FAISS index (gitignored)
└── maternal_knowledge_meta.json # Chunk metadata (gitignored)
```

### Index Files
- `maternal_knowledge_en.index`: FAISS vector index (~50MB)
- `maternal_knowledge_meta.json`: Chunk metadata with source attribution

## Configuration

### Chunk Settings
```python
CHUNK_SIZE = 1200      # Characters per chunk
CHUNK_OVERLAP = 200    # Overlap for context continuity
```

### Search Settings
```python
TOP_K = 3              # Return top 3 most relevant chunks
```

### Response Integration
```python
# Only use 1-2 sentences from top result for natural flow
sentences = chunk_text.split('. ')
natural_info = '. '.join(sentences[:2])
```

## Testing

### Run RAG Tests
```bash
cd backend
pytest tests/test_rag_maternal_e2e.py -v
```

### Test Coverage
- ✅ Pregnancy anxiety with knowledge integration
- ✅ Postpartum depression information
- ✅ Newborn care guidance
- ✅ Crisis bypass (no RAG for emergencies)
- ✅ Natural response validation (no verbose citations)
- ✅ Multilingual support
- ✅ Metadata completeness

## Performance

- **Index Build**: 5-10 minutes (one-time)
- **Query Latency**: <50ms
- **Cache Hit**: <5ms (uses cached text)
- **Total Response**: ~200-500ms (including NLP + RAG + translation)

## Maintenance

### Rebuild Index
```bash
python scripts/build_maternal_index.py
```

### Clear Cache
```bash
rm -rf app/rag/cache/*
rm -rf app/rag/texts/*
rm app/rag/maternal_knowledge_en.index
rm app/rag/maternal_knowledge_meta.json
```

### Add New Sources
Edit `app/rag/manifest.py`:
```python
SOURCES.append(RagSource(
    id="new_source_id",
    url="https://example.org/maternal-health",
    title="Example Maternal Health Guide",
    topic="pregnancy_overview",
))
```

Then rebuild: `python scripts/build_maternal_index.py`

## Integration Status

✅ **Integrated into `chat_service.py`**  
✅ **Startup index build in `main.py`**  
✅ **CLI tool for manual builds**  
✅ **End-to-end tests**  
✅ **Natural response integration**  
✅ **Crisis safety bypass**  
✅ **Multilingual support**

## Design Philosophy

**Natural Over Academic**: Responses sound like a supportive health coach, not a medical textbook.

**Safety First**: Crisis situations never use RAG, only tested crisis templates with hotlines.

**Source Transparency**: Sources tracked in metadata but not displayed inline unless user asks.

**Graceful Degradation**: If RAG fails, system continues with empathetic templates.

---

**Status**: ✅ Fully Implemented and Tested
