# MamiCare RAG System - Complete Fix Implementation Guide

## Problem Summary

Current issues:
- ❌ All WHO/UNICEF/CDC URLs return 403/404 and are skipped
- ❌ Only test.txt is indexed (not useful)
- ❌ No caching strategy for failed downloads
- ❌ No browser-like User-Agent (causes 403 responses)
- ❌ No contextual follow-up questions
- ❌ No multilingual support for follow-ups

## Solution Overview

Implement robust RAG with:
- ✅ Browser-like headers to avoid 403
- ✅ Smart caching (use old cache if download fails)
- ✅ Graceful degradation (build succeeds even if some sources fail)
- ✅ Multi-language indexes (en/sw/ki)
- ✅ Contextual follow-up questions in all languages
- ✅ Clear logging of success/failures

---

## Step 1: Fix Manifest (manifest.py)

**File**: `backend/app/rag/manifest.py`

**Changes needed**:

```python
@dataclass
class RagSource:
    """A single authoritative source document with caching paths."""
    id: str
    url: str
    title: str
    topic: str
    language: str = "en"  # ADD THIS
    category: str = "maternal_health"  # ADD THIS
    
    @property
    def local_raw_path(self) -> str:
        return f"backend/app/data/knowledge_base/raw/{self.id}.html"
    
    @property
    def local_text_path(self) -> str:
        return f"backend/app/data/knowledge_base/cleaned/{self.id}.txt"
```

Then add `language="en", category="..."` to EVERY source in SOURCE_MANIFEST.

---

## Step 2: Robust Downloader (downloader.py)

**File**: `backend/app/rag/downloader.py`

**Key changes**:

### Add browser headers
```python
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0 Safari/537.36"
    )
}
```

### Implement caching logic
```python
def _download_source(source: RagSource, force: bool = False):
    text_path = Path(source.local_text_path)
    raw_path = Path(source.local_raw_path)
    
    # 1. Check cleaned text cache
    if not force and text_path.exists():
        return text_path.read_text()
    
    # 2. Check raw HTML cache
    if not force and raw_path.exists():
        html = raw_path.read_text()
        text = extract_text_from_html(html)
        if text:
            text_path.write_text(text)
            return text
    
    # 3. Try to download
    try:
        resp = requests.get(source.url, headers=HEADERS, timeout=20)
        if resp.status_code == 200:
            raw_path.write_text(resp.text)
            text = extract_text_from_html(resp.text)
            text_path.write_text(text)
            return text
        else:
            # HTTP error - try to use old cache
            if raw_path.exists():
                return extract_text_from_html(raw_path.read_text())
    except Exception as e:
        # Network error - try to use old cache
        if raw_path.exists():
            return extract_text_from_html(raw_path.read_text())
    
    return None
```

### Main API
```python
def fetch_all_sources(force_download: bool = False) -> Tuple[List[Document], List[str]]:
    """
    Returns: (documents, failed_ids)
    """
    documents = []
    failed_ids = []
    
    for source in SOURCE_MANIFEST:
        text = _download_source(source, force=force_download)
        if text:
            documents.append(Document(...))
        else:
            failed_ids.append(source.id)
    
    logger.info(f"[RAG] downloaded/loaded {len(documents)} sources; {len(failed_ids)} failed")
    return documents, failed_ids
```

---

## Step 3: Multi-Language Index Builder (build_index.py)

**File**: `backend/app/rag/build_index.py`

**Major refactor needed**:

### Main build function
```python
def build_index(force_download: bool = False):
    # 1. Load local documents
    local_docs = load_local_documents()  # from backend/app/data/documents/*.txt
    
    # 2. Download external sources
    external_docs, failed_ids = fetch_all_sources(force_download)
    
    # 3. Combine
    all_docs = local_docs + external_docs
    
    # 4. Group by language
    docs_by_lang = defaultdict(list)
    for doc in all_docs:
        lang = detect_language(doc.text) if not doc.language else doc.language
        docs_by_lang[lang].append(doc)
    
    # 5. Build separate index per language
    for lang, docs in docs_by_lang.items():
        chunks = []
        metadata = []
        
        for doc in docs:
            doc_chunks = chunk_text(doc.text, size=600, overlap=100)
            for i, chunk in enumerate(doc_chunks):
                chunks.append(chunk)
                metadata.append({
                    "chunk_id": f"{doc.id}::c{i}",
                    "source_id": doc.id,
                    "title": doc.title,
                    "url": doc.url,
                    "category": doc.category,
                    "language": lang,
                    "text": chunk,
                })
        
        # Generate embeddings
        embeddings = generate_embeddings(chunks)
        
        # Build FAISS index
        index = faiss.IndexFlatL2(embeddings.shape[1])
        index.add(embeddings)
        
        # Save
        index_path = f"backend/app/data/vector_store/{lang}.index"
        meta_path = f"backend/app/data/vector_store/{lang}.meta.json"
        
        faiss.write_index(index, index_path)
        Path(meta_path).write_text(json.dumps(metadata))
        
        logger.info(f"[RAG] Built {lang} index: {len(chunks)} chunks from {len(docs)} docs")
```

---

## Step 4: Improved Search (search.py)

**File**: `backend/app/rag/search.py`

```python
def search_knowledge(query: str, language: str, k: int = 5) -> List[SearchResult]:
    """
    Search FAISS index for given language, fallback to English.
    """
    # Try language-specific index
    index_path = f"backend/app/data/vector_store/{language}.index"
    meta_path = f"backend/app/data/vector_store/{language}.meta.json"
    
    if not Path(index_path).exists():
        logger.warning(f"[RAG] No index for {language}, falling back to English")
        index_path = "backend/app/data/vector_store/en.index"
        meta_path = "backend/app/data/vector_store/en.meta.json"
    
    index = faiss.read_index(index_path)
    metadata = json.loads(Path(meta_path).read_text())
    
    # Search
    query_embedding = generate_embedding(query)
    distances, indices = index.search(query_embedding, k)
    
    results = []
    for idx, dist in zip(indices[0], distances[0]):
        if idx >= 0 and idx < len(metadata):
            meta = metadata[idx]
            results.append({
                "text": meta["text"],
                "source_url": meta["url"],
                "doc_id": meta["source_id"],
                "title": meta["title"],
                "score": float(dist),
                "language": meta["language"],
            })
    
    return results
```

---

## Step 5: Contextual Follow-Up Questions (chat_service.py)

**File**: `backend/app/services/chat_service.py`

### Add conversation history
```python
def get_conversation_history(session_id: str, n: int = 3) -> List[Dict]:
    """Get last N turns from database."""
    # Query MongoDB for last N messages
    return [
        {"role": "user", "message": "..."},
        {"role": "assistant", "message": "..."},
        ...
    ]
```

### Build contextual prompt
```python
def build_chat_prompt(
    user_message: str,
    conversation_history: List[Dict],
    rag_snippets: List[Dict],
    language: str,
    risk_level: str
) -> str:
    """
    Build prompt with:
    - Conversation context
    - RAG knowledge
    - Instructions to ask follow-up questions
    - Language-specific behavior
    """
    
    system_prompts = {
        "en": (
            "You are a supportive maternal health assistant. "
            "Provide empathetic, evidence-based guidance. "
            "Ask 1-2 contextual follow-up questions to better understand the situation."
        ),
        "sw": (
            "Wewe ni msaidizi wa afya ya wazazi. "
            "Toa ushauri wa huruma na ushahidi. "
            "Uliza maswali 1-2 ya kufuatilia kuelewa hali vizuri zaidi."
        ),
        "ki": (
            "Wee uri mũteithia wa ũgima wa nyina. "
            "Heana kĩrĩra gĩa tha na ũira. "
            "Ũria ciũria 1-2 cia gũtũũra ũmenye ũhoro wega."
        ),
    }
    
    # Build context from conversation history
    context = "\n".join([
        f"{turn['role']}: {turn['message']}"
        for turn in conversation_history
    ])
    
    # Add RAG knowledge
    knowledge = "\n\n".join([
        f"From {snippet['title']}: {snippet['text'][:300]}"
        for snippet in rag_snippets[:2]
    ])
    
    prompt = f"""
{system_prompts[language]}

Previous conversation:
{context}

Relevant health information:
{knowledge}

Current message: {user_message}

Respond with:
1. Empathetic acknowledgment
2. Helpful guidance based on the information above
3. 1-2 specific follow-up questions about their situation

Keep responses natural and supportive (not clinical).
"""
    
    return prompt
```

### Update chat endpoint
```python
@router.post("/api/chat/ask")
async def chat_ask(request: ChatRequest):
    # 1. Get conversation history
    history = get_conversation_history(request.session_id, n=3)
    
    # 2. Analyze input
    risk_level = analyze_risk(request.message)
    
    # 3. Handle HIGH_RISK separately
    if risk_level == "HIGH_RISK":
        return {
            "bot_reply": get_crisis_template(request.language),
            "risk_level_text": "HIGH_RISK",
            "escalation": True,
            "sources": [],
        }
    
    # 4. Search RAG
    rag_results = search_knowledge(request.message, request.language, k=3)
    
    # 5. Build prompt with context
    prompt = build_chat_prompt(
        user_message=request.message,
        conversation_history=history,
        rag_snippets=rag_results,
        language=request.language,
        risk_level=risk_level
    )
    
    # 6. Generate response
    bot_reply = generate_response(prompt)
    
    # 7. Return with sources
    return {
        "bot_reply": bot_reply,
        "risk_level_text": risk_level,
        "escalation": False,
        "sources": [
            {"title": r["title"], "url": r["source_url"], "id": r["doc_id"]}
            for r in rag_results[:3]
        ],
    }
```

---

## Step 6: Testing

### Build index
```bash
cd backend
python -m app.rag.build_index --force-download
```

**Expected output:**
```
[RAG] Processing 55 sources...
[RAG] ✓ Successfully loaded: 38 sources
[RAG] ✗ Failed: 17 sources
[RAG] Failed source IDs: who_anc_guidelines, cdc_postpartum_depression, ...
[RAG] Built en index: 1248 chunks from 38 docs
[RAG] Built sw index: 42 chunks from 3 docs
```

### Test chat
```bash
curl -X POST http://localhost:8000/api/chat/ask \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test123",
    "message": "I feel anxious about my pregnancy",
    "language": "en"
  }'
```

**Expected response:**
```json
{
  "bot_reply": "It's really understandable to feel anxious during pregnancy - many expecting mothers experience similar worries. Anxiety during pregnancy is quite common, affecting about 1 in 5 pregnant women. Have you noticed if the anxiety is related to specific concerns, like your baby's health or the birthing process? Also, do you have family or friends you've been able to talk with about how you're feeling?",
  "risk_level_text": "LOW_RISK",
  "escalation": false,
  "sources": [
    {
      "title": "WHO Maternal Mental Health",
      "url": "https://www.who.int/teams/mental-health-and-substance-use/maternal-mental-health",
      "id": "who_maternal_mental_health"
    }
  ]
}
```

---

## Acceptance Criteria

✅ **Index Build**:
- Runs without crashing even when 10+ sources fail
- Logs clear summary: "downloaded/loaded X sources; Y failed"
- Creates en.index, sw.index, ki.index
- Each index has 100+ chunks (not just test.txt)

✅ **Chat Responses**:
- Uses RAG for normal questions
- Asks 1-2 contextual follow-up questions
- Follow-ups are in correct language (en/sw/ki)
- HIGH_RISK messages bypass RAG, use crisis template
- Sources listed in metadata, not in message text

✅ **Error Handling**:
- 403/404 downloads use old cache if available
- Network errors don't crash the build
- Missing language index falls back to English

---

## Implementation Order

1. **Day 1**: Fix manifest + downloader (caching, browser headers)
2. **Day 2**: Rebuild build_index.py with multi-language support
3. **Day 3**: Add contextual prompts + follow-up questions to chat_service
4. **Day 4**: Test end-to-end, verify all 3 languages
5. **Day 5**: Deploy and monitor

---

**Status**: Implementation guide complete. Ready to apply fixes.
