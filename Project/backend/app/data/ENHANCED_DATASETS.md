# Enhanced Datasets for MamiCare Model Training

This document describes the additional datasets added to improve model intelligence for MamiCare.

## Overview

The original MamiCare system used rule-based heuristics for NLP tasks. To improve model intelligence, we've added several datasets focused on:

- **Maternal Health Conversations** - For intent detection and sentiment analysis
- **Mental Health Severity Prediction** - For risk classification
- **Depression/Anxiety Text Classification** - For improved emotional understanding
- **Mental Health QA** - For enhancing RAG responses
- **GoEmotions** - For fine-grained emotion analysis

## Datasets

### 1. Maternal Health Conversations (`maternal_health_conversations.csv`)

**Source**: Hugging Face - `tuc111/mhgen-maternal-health-convos`

**Purpose**: Train intent detection and sentiment analysis models on real maternal health conversations.

**Use Cases**:
- Intent classification (greeting, expressing_overwhelm, seeking_information, etc.)
- Sentiment analysis specific to maternal mental health contexts
- Understanding natural language patterns in healthcare conversations

**Processing**: Use `process_datasets.py` to convert to intent training format.

### 2. Mental Health Severity Dataset (`mental_health_severity.csv`)

**Source**: Hugging Face - `mental-health-reasoning-ai/mental-health-severity` or alternatives

**Purpose**: Train risk classification models to predict LOW/MODERATE/HIGH_RISK from text.

**Use Cases**:
- Replace keyword-based risk classifier with ML model
- Better understanding of severity indicators
- Multilingual support for risk assessment

**Processing**: Maps severity levels to risk categories (low → LOW_RISK, moderate → MODERATE_RISK, high → HIGH_RISK).

### 3. Depression/Anxiety Text Classification (`depression_anxiety_text.csv`)

**Source**: Hugging Face - Mental health classification datasets or Reddit mental health datasets

**Purpose**: Improve detection of depression and anxiety indicators in text.

**Use Cases**:
- Enhanced symptom extraction
- Better sentiment analysis for mental health contexts
- Risk classification refinement

**Processing**: Filters and formats text-label pairs for classification training.

### 4. Mental Health QA Dataset (`mental_health_qa.csv`)

**Source**: Hugging Face - `mental-health-reasoning-ai/MHQA` or alternatives

**Purpose**: Enhance RAG knowledge base with expert-verified Q&A pairs.

**Use Cases**:
- Improve RAG retrieval quality
- Add more contextually relevant responses
- Support better answer generation

**Processing**: Extracts question-answer pairs for RAG enrichment.

### 5. GoEmotions Dataset (`go_emotions.csv`)

**Source**: Hugging Face - `go_emotions`

**Purpose**: Fine-grained emotion classification beyond basic sentiment (sad/positive/neutral).

**Use Cases**:
- More nuanced emotion detection
- Better understanding of emotional states
- Improved context for risk assessment

**Processing**: Filters for mental health-relevant emotions (sadness, anger, fear, anxiety, grief, etc.).

### 6. Maternal Health Urgency Detection (`maternal_health_urgency.csv`)

**Source**: Hugging Face - `IDinsight/urgency_detection_maternal_health_synthetic`

**Purpose**: Expand risk-classification coverage with high-confidence urgent maternal health messages tied to symptom rules.

**Use Cases**:
- Additional positive samples for HIGH_RISK and MODERATE_RISK classification
- Broader coverage of physical and emotional symptom narratives (e.g., chest pain, shortness of breath)
- Confidence scores that allow soft-labeling between high and moderate risk

**Processing**: `process_datasets.py` maps `generated_user_message` to text and uses the provided `confidence` to label records as HIGH_RISK (`confidence >= 0.7`) or MODERATE_RISK (`confidence < 0.7`).

## Usage

### Download Datasets

Run the enhanced download script:

```bash
python backend/app/data/download_data.py
```

This will download all core and enhanced datasets to `backend/app/data/raw/`.

### Process for Training

Process downloaded datasets into training-ready formats:

```bash
python backend/app/data/process_datasets.py
```

This creates processed datasets in `backend/app/data/processed/`:
- `intent_training.csv` - For intent classification
- `sentiment_training.csv` - For sentiment analysis
- `risk_classification_training.csv` - For risk assessment
- `rag_qa_enrichment.json` - For RAG knowledge base

### Integration with Models

#### Intent Model Training

```python
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC
import pandas as pd

df = pd.read_csv("backend/app/data/processed/intent_training.csv")
X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["intent"], test_size=0.2
)

vectorizer = TfidfVectorizer(max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

model = SVC(kernel="linear")
model.fit(X_train_vec, y_train)
# Evaluate and save model
```

#### Risk Classification Training

```python
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from datasets import Dataset

df = pd.read_csv("backend/app/data/processed/risk_classification_training.csv")
dataset = Dataset.from_pandas(df)

tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
model = AutoModelForSequenceClassification.from_pretrained(
    "distilbert-base-uncased",
    num_labels=3  # LOW_RISK, MODERATE_RISK, HIGH_RISK
)

# Train using Hugging Face Trainer
```

#### RAG Enrichment

```python
import json

with open("backend/app/data/processed/rag_qa_enrichment.json") as f:
    qa_pairs = json.load(f)

# Add to knowledge base documents
for qa in qa_pairs:
    # Format and add to knowledge base directory
    # Then rebuild RAG index
```

## Next Steps

1. **Train ML Models**: Use processed datasets to train DistilBERT/RoBERTa models for intent, sentiment, and risk classification.

2. **Update Heuristics**: Replace rule-based models in `backend/app/ml/` with trained models.

3. **Evaluate Performance**: Compare ML model performance against current heuristics using validation sets.

4. **Multilingual Expansion**: Use multilingual datasets to train models supporting Kiswahili and Gikuyu.

5. **Fine-tuning**: Fine-tune pre-trained models on maternal mental health specific data.

## Dataset Notes

- Some datasets may require Hugging Face authentication or specific access permissions
- Download scripts include fallback mechanisms if primary sources are unavailable
- All datasets are anonymized and contain no personally identifiable information
- Datasets are used for training only - no user data is collected or stored

## References

- Hugging Face Datasets: https://huggingface.co/datasets
- Maternal Health Conversations: `tuc111/mhgen-maternal-health-convos`
- Mental Health Datasets: Various sources listed in download script

