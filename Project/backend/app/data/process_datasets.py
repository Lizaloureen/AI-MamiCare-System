"""Utilities for processing downloaded datasets into training-ready formats.

This module provides functions to transform raw datasets into formats suitable
for training intent, sentiment, risk classification, and RAG models.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

try:
    import pandas as pd
except ImportError:
    pd = None

DATA_DIR = Path(__file__).resolve().parent
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_DIR.mkdir(exist_ok=True)


def _load_manual_samples(file_name: str, columns: List[str]) -> Optional["pd.DataFrame"]:
    """Load manually curated samples from the raw data directory."""
    if pd is None:
        return None

    path = RAW_DIR / file_name
    if not path.exists():
        return None

    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)

        if not isinstance(data, list):
            raise ValueError("Manual samples must be a list of objects.")

        df = pd.DataFrame(data)
        missing = [column for column in columns if column not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        df = df[columns].dropna()
        df = df[df[columns[0]].astype(str).str.len() > 0]
        return df
    except Exception as exc:
        print(f"[warn] Failed to load manual samples from {file_name}: {exc}")
        return None


def process_conversations_for_intent() -> Optional[pd.DataFrame]:
    """Process maternal health conversations for intent classification training."""
    if pd is None:
        print("[warn] pandas required for processing")
        return None

    source = RAW_DIR / "maternal_health_conversations.csv"
    if not source.exists():
        print(f"[skip] {source.name} not found")
        return None

    try:
        import json
        import ast
        df = pd.read_csv(source)
        
        processed_list = []
        
        # Extract conversations and infer intents from turn types
        if "conversation" in df.columns:
            for idx, row in df.iterrows():
                try:
                    # Parse conversation column
                    conv_val = row["conversation"]
                    if pd.isna(conv_val):
                        continue
                        
                    # Try to parse as string representation of dict
                    conv_str = str(conv_val)
                    if not conv_str.startswith("{"):
                        continue
                    
                    try:
                        conv_data = ast.literal_eval(conv_str)
                    except (ValueError, SyntaxError):
                        # Might be numpy array representation
                        try:
                            import numpy as np
                            conv_data = eval(conv_str.replace('array', 'list').replace("dtype=object", ""))
                        except:
                            continue
                    
                    if not isinstance(conv_data, dict):
                        continue
                    
                    if "turns" not in conv_data:
                        continue
                    
                    turns = conv_data["turns"]
                    if not isinstance(turns, list):
                        # Might be numpy array
                        import numpy as np
                        if isinstance(turns, np.ndarray):
                            turns = turns.tolist()
                        else:
                            continue
                    
                    for turn in turns:
                        if not isinstance(turn, dict):
                            continue
                        
                        if "content" not in turn or "turn_type" not in turn:
                            continue
                        
                        text = str(turn["content"])
                        if len(text) < 10:
                            continue
                        
                        turn_type = str(turn.get("turn_type", "")).lower()
                        
                        # Map turn types to intents
                        intent_mapping = {
                            "greeting": "greeting",
                            "question": "seeking_information",
                            "information": "seeking_information",
                            "response": "general_support",
                            "expressing": "expressing_overwhelm",
                            "advice": "general_support",
                        }
                        intent = intent_mapping.get(turn_type, "general_support")
                        
                        processed_list.append({"text": text, "intent": intent})
                except Exception as exc:
                    # Skip this row and continue
                    continue
        
        if not processed_list:
            print("[warn] Could not extract conversations from dataset")
            return None
        
        processed = pd.DataFrame(processed_list)
        processed = processed.dropna(subset=["text", "intent"])
        
        # Ensure we have multiple intents
        intent_counts = processed["intent"].value_counts()
        if len(intent_counts) < 2:
            # Create additional intent categories from text content
            def infer_intent_from_text(text: str) -> str:
                text_lower = text.lower()
                if any(word in text_lower for word in ["hello", "hi", "hey", "good morning"]):
                    return "greeting"
                if any(word in text_lower for word in ["how", "what", "why", "when", "where", "can i", "should i"]):
                    return "seeking_information"
                if any(word in text_lower for word in ["overwhelmed", "stressed", "anxious", "worried", "can't cope"]):
                    return "expressing_overwhelm"
                if any(word in text_lower for word in ["scared", "fear", "panic", "distressed"]):
                    return "expressing_distress"
                if any(word in text_lower for word in ["epds", "mood", "depression", "screening"]):
                    return "checking_mood"
                return "general_support"
            
            # If only one intent, try to diversify
            if len(intent_counts) == 1:
                processed["intent"] = processed["text"].apply(infer_intent_from_text)

        processed = processed.dropna(subset=["text", "intent"])
        processed = processed[processed["text"].str.len() > 10]

        manual_files = [
            "manual_intent_samples.json",
            "manual_intent_expanded.json",
        ]
        for manual_file in manual_files:
            manual_intent = _load_manual_samples(manual_file, ["text", "intent"])
            if manual_intent is not None and not manual_intent.empty:
                processed = pd.concat([processed, manual_intent], ignore_index=True)

        processed = processed.drop_duplicates(subset=["text"]).reset_index(drop=True)

        destination = PROCESSED_DIR / "intent_training.csv"
        processed.to_csv(destination, index=False)
        print(f"[ok] Processed {len(processed)} intent examples to {destination}")
        print(f"[info] Intent distribution: {processed['intent'].value_counts().to_dict()}")
        return processed
    except Exception as exc:
        print(f"[warn] Failed to process conversations: {exc}")
        import traceback
        traceback.print_exc()
        return None


def process_for_sentiment() -> Optional[pd.DataFrame]:
    """Process datasets for sentiment analysis training."""
    if pd is None:
        print("[warn] pandas required for processing")
        return None

    processed_list = []
    
    # Process emotion dataset
    for split in ("train", "validation", "test"):
        source = RAW_DIR / f"emotion_{split}.csv"
        if source.exists():
            try:
                df = pd.read_csv(source)
                if "text" in df.columns and "label_name" in df.columns:
                    # Map emotion labels to sentiment categories
                    emotion_to_sentiment = {
                        "sadness": "sad",
                        "joy": "positive",
                        "anger": "sad",  # Negative sentiment
                        "fear": "sad",
                        "surprise": "neutral",
                        "love": "positive",
                    }
                    df["sentiment"] = df["label_name"].str.lower().map(
                        lambda x: emotion_to_sentiment.get(str(x), "neutral")
                    )
                    processed_list.append(df[["text", "sentiment"]])
                elif "text" in df.columns and "label" in df.columns:
                    # Try numeric label mapping
                    label_mapping = {0: "sadness", 1: "joy", 2: "love", 3: "anger", 4: "fear", 5: "surprise"}
                    emotion_names = df["label"].map(lambda x: label_mapping.get(int(x), "neutral"))
                    emotion_to_sentiment = {
                        "sadness": "sad",
                        "joy": "positive",
                        "love": "positive",
                        "anger": "sad",
                        "fear": "sad",
                        "surprise": "neutral",
                    }
                    df["sentiment"] = emotion_names.map(lambda x: emotion_to_sentiment.get(str(x), "neutral"))
                    processed_list.append(df[["text", "sentiment"]])
            except Exception as exc:
                print(f"[warn] Failed to process {source.name}: {exc}")
                import traceback
                traceback.print_exc()
    
    # Process GoEmotions
    source = RAW_DIR / "go_emotions.csv"
    if source.exists():
        try:
            df = pd.read_csv(source)
            # Map fine-grained emotions to sentiment
            if "text" in df.columns:
                # GoEmotions might have different column names
                emotion_col = None
                for col in df.columns:
                    if "emotion" in col.lower() or "label" in col.lower():
                        emotion_col = col
                        break
                
                if emotion_col:
                    df["sentiment"] = df[emotion_col].apply(
                        lambda x: _map_emotion_to_sentiment(str(x).lower())
                    )
                    processed_list.append(df[["text", "sentiment"]])
                else:
                    # Try to infer sentiment from text directly
                    def infer_sentiment(text: str) -> str:
                        text_lower = str(text).lower()
                        positive_words = ["happy", "good", "great", "excited", "joy", "love", "grateful"]
                        negative_words = ["sad", "angry", "fear", "worried", "anxious", "stressed", "overwhelmed"]
                        if any(word in text_lower for word in positive_words):
                            return "positive"
                        if any(word in text_lower for word in negative_words):
                            return "sad"
                        return "neutral"
                    df["sentiment"] = df["text"].apply(infer_sentiment)
                    processed_list.append(df[["text", "sentiment"]])
        except Exception as exc:
            print(f"[warn] Failed to process GoEmotions: {exc}")
            import traceback
            traceback.print_exc()
    
    if not processed_list:
        print("[skip] No sentiment data found")
        return None
    
    combined = pd.concat(processed_list, ignore_index=True)
    combined = combined.dropna(subset=["text", "sentiment"])
    combined = combined[combined["text"].str.len() > 10]

    manual_sentiment = _load_manual_samples("manual_sentiment_samples.json", ["text", "sentiment"])
    if manual_sentiment is not None and not manual_sentiment.empty:
        combined = pd.concat([combined, manual_sentiment], ignore_index=True)
        combined = combined.drop_duplicates(subset=["text"]).reset_index(drop=True)
    
    # Ensure we have multiple sentiment classes
    sentiment_counts = combined["sentiment"].value_counts()
    if len(sentiment_counts) < 2:
        print(f"[warn] Only found one sentiment class: {sentiment_counts.index[0]}")
        # Try to diversify based on text content
        def diversify_sentiment(row):
            text_lower = str(row["text"]).lower()
            if any(word in text_lower for word in ["happy", "good", "great", "excited", "joy", "love", "grateful", "hopeful"]):
                return "positive"
            if any(word in text_lower for word in ["sad", "angry", "fear", "worried", "anxious", "stressed", "overwhelmed", "down", "depressed"]):
                return "sad"
            return "neutral"
        combined["sentiment"] = combined.apply(lambda row: diversify_sentiment(row), axis=1)
    
    destination = PROCESSED_DIR / "sentiment_training.csv"
    combined.to_csv(destination, index=False)
    print(f"[ok] Processed {len(combined)} sentiment examples to {destination}")
    print(f"[info] Sentiment distribution: {combined['sentiment'].value_counts().to_dict()}")
    return combined


def _map_emotion_to_sentiment(emotion_str: str) -> str:
    """Map GoEmotions to sentiment categories."""
    emotion_str = emotion_str.lower()
    positive_emotions = ["joy", "love", "gratitude", "optimism", "excitement"]
    negative_emotions = ["sadness", "anger", "fear", "anxiety", "grief", "disappointment", "nervousness"]
    
    if any(e in emotion_str for e in positive_emotions):
        return "positive"
    if any(e in emotion_str for e in negative_emotions):
        return "sad"
    return "neutral"


def process_for_risk_classification() -> Optional[pd.DataFrame]:
    """Process datasets for risk classification training."""
    if pd is None:
        print("[warn] pandas required for processing")
        return None

    processed_list = []
    
    # Process maternal health risk dataset - create text from risk levels
    source = RAW_DIR / "maternal_health_risk.csv"
    if source.exists():
        try:
            df = pd.read_csv(source)
            # Map risk level columns to standardized format
            if "RiskLevel" in df.columns:
                risk_mapping = {
                    "low risk": "LOW_RISK",
                    "low": "LOW_RISK",
                    "moderate risk": "MODERATE_RISK",
                    "moderate": "MODERATE_RISK",
                    "high risk": "HIGH_RISK",
                    "high": "HIGH_RISK",
                }
                df["risk_level"] = df["RiskLevel"].str.lower().map(lambda x: risk_mapping.get(str(x), "LOW_RISK"))
                
                # Create synthetic text descriptions from health metrics
                def create_risk_text(row) -> str:
                    risk_lower = str(row["RiskLevel"]).lower()
                    bp_text = f"blood pressure {int(row.get('SystolicBP', 0))}/{int(row.get('DiastolicBP', 0))}"
                    hr_text = f"heart rate {int(row.get('HeartRate', 0))}"
                    temp_text = f"temperature {row.get('BodyTemp', 0)}"
                    bs_text = f"blood sugar {row.get('BS', 0)}"
                    
                    if "high" in risk_lower:
                        return f"I am experiencing {bp_text} with {hr_text} and {temp_text}. My blood sugar is {bs_text}. I feel very concerned about my health."
                    elif "moderate" in risk_lower:
                        return f"My {bp_text} and {hr_text} are elevated. Temperature is {temp_text} and blood sugar is {bs_text}. I'm worried."
                    else:
                        return f"My {bp_text} and {hr_text} seem normal. Temperature {temp_text}, blood sugar {bs_text}."
                
                df["text"] = df.apply(create_risk_text, axis=1)
                processed_list.append(df[["text", "risk_level"]])
        except Exception as exc:
            print(f"[warn] Failed to process maternal health risk dataset: {exc}")

    urgency_source = RAW_DIR / "maternal_health_urgency.csv"
    if urgency_source.exists():
        try:
            df = pd.read_csv(urgency_source)
            if "generated_user_message" in df.columns:
                df["text"] = df["generated_user_message"].astype(str)
                df["risk_level"] = "HIGH_RISK"
                if "confidence" in df.columns:
                    try:
                        df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")
                        df.loc[df["confidence"] < 0.7, "risk_level"] = "MODERATE_RISK"
                    except Exception:
                        pass
                processed_list.append(df[["text", "risk_level"]])
        except Exception as exc:
            print(f"[warn] Failed to process maternal health urgency dataset: {exc}")

    # Process emotion dataset - map negative emotions to risk levels
    for split in ("train", "validation", "test"):
        source = RAW_DIR / f"emotion_{split}.csv"
        if source.exists():
            try:
                df = pd.read_csv(source)
                if "text" in df.columns and "label" in df.columns:
                    # Map emotions to risk levels
                    def emotion_to_risk(label: str) -> str:
                        label_lower = str(label).lower()
                        high_risk_emotions = ["sadness", "fear", "anger"]
                        moderate_risk_emotions = ["surprise", "disgust"]
                        if any(emotion in label_lower for emotion in high_risk_emotions):
                            return "HIGH_RISK"
                        if any(emotion in label_lower for emotion in moderate_risk_emotions):
                            return "MODERATE_RISK"
                        return "LOW_RISK"
                    
                    df["risk_level"] = df["label"].apply(emotion_to_risk)
                    processed_list.append(df[["text", "risk_level"]])
            except Exception as exc:
                print(f"[warn] Failed to process emotion {split}: {exc}")
    
    # Process GoEmotions - map negative emotions to risk
    source = RAW_DIR / "go_emotions.csv"
    if source.exists():
        try:
            df = pd.read_csv(source)
            if "text" in df.columns:
                # Use emotion labels to infer risk
                emotion_col = [col for col in df.columns if "emotion" in col.lower() or col == "label"][0] if any("emotion" in col.lower() or col == "label" for col in df.columns) else None
                if emotion_col:
                    def go_emotion_to_risk(emotion: str) -> str:
                        emotion_str = str(emotion).lower()
                        high_risk_emotions = ["sadness", "fear", "anger", "anxiety", "grief", "disappointment"]
                        moderate_risk_emotions = ["nervousness", "disgust"]
                        if any(e in emotion_str for e in high_risk_emotions):
                            return "HIGH_RISK"
                        if any(e in emotion_str for e in moderate_risk_emotions):
                            return "MODERATE_RISK"
                        return "LOW_RISK"
                    
                    df["risk_level"] = df[emotion_col].apply(go_emotion_to_risk)
                    processed_list.append(df[["text", "risk_level"]])
        except Exception as exc:
            print(f"[warn] Failed to process GoEmotions for risk: {exc}")
    
    if not processed_list:
        print("[skip] No risk classification data found")
        return None
    
    combined = pd.concat(processed_list, ignore_index=True)
    combined = combined.dropna(subset=["text", "risk_level"])
    combined = combined[combined["text"].str.len() > 10]

    manual_risk = _load_manual_samples("manual_risk_samples.json", ["text", "risk_level"])
    if manual_risk is not None and not manual_risk.empty:
        manual_risk["risk_level"] = manual_risk["risk_level"].astype(str).str.upper()
        combined = pd.concat([combined, manual_risk], ignore_index=True)
        combined = combined.drop_duplicates(subset=["text"]).reset_index(drop=True)
    
    destination = PROCESSED_DIR / "risk_classification_training.csv"
    combined.to_csv(destination, index=False)
    print(f"[ok] Processed {len(combined)} risk examples to {destination}")
    return combined


def process_qa_for_rag() -> Optional[List[Dict]]:
    """Process QA datasets to enhance RAG knowledge base."""
    if pd is None:
        print("[warn] pandas required for processing")
        return None

    qa_pairs = []
    
    source = RAW_DIR / "mental_health_qa.csv"
    if source.exists():
        try:
            df = pd.read_csv(source)
            # Extract question-answer pairs
            if "question" in df.columns and "answer" in df.columns:
                for _, row in df.iterrows():
                    qa_pairs.append({
                        "question": str(row["question"]),
                        "answer": str(row["answer"]),
                        "source": "mental_health_qa",
                    })
            elif "text" in df.columns and "label" in df.columns:
                # Alternative format
                for _, row in df.iterrows():
                    qa_pairs.append({
                        "question": str(row["text"]),
                        "answer": str(row["label"]),
                        "source": "mental_health_qa",
                    })
        except Exception as exc:
            print(f"[warn] Failed to process QA dataset: {exc}")
    
    if not qa_pairs:
        print("[skip] No QA data found")
        return None
    
    destination = PROCESSED_DIR / "rag_qa_enrichment.json"
    with destination.open("w", encoding="utf-8") as f:
        json.dump(qa_pairs, f, indent=2, ensure_ascii=False)
    
    print(f"[ok] Processed {len(qa_pairs)} QA pairs to {destination}")
    return qa_pairs


def process_all() -> None:
    """Process all available datasets into training-ready formats."""
    print("[info] Processing datasets for model training...")
    
    process_conversations_for_intent()
    process_for_sentiment()
    process_for_risk_classification()
    process_qa_for_rag()
    
    print("[ok] Dataset processing complete.")
    print(f"[info] Processed datasets available in: {PROCESSED_DIR}")


if __name__ == "__main__":
    process_all()

