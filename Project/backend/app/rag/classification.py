"""Document classification for maternal health content."""

from typing import Dict, List, Set
import logging

logger = logging.getLogger(__name__)

# Topic keywords for classification
TOPIC_KEYWORDS = {
    "anxiety": ["anxiety", "panic attack", "worry a lot", "nervous all the time", "anxious", "panic", "fear"],
    "depression": ["postpartum depression", "feeling hopeless", "low mood", "loss of interest", "ppd", "depressed", "sadness"],
    "breastfeeding": ["breastfeeding", "latching", "milk supply", "exclusive breastfeeding", "nursing", "breast milk"],
    "baby_health": ["newborn", "baby health", "fever in baby", "vaccination", "immunization", "infant health"],
    "danger_signs": ["bleeding", "severe headache", "blurred vision", "chest pain", "shortness of breath", "emergency"],
    "nutrition": ["nutrition", "diet", "vitamins", "folic acid", "iron", "calcium", "healthy eating"],
    "physical_health": ["exercise", "physical activity", "rest", "sleep", "fatigue", "pain"],
    "mental_health": ["mental health", "emotional wellbeing", "mood", "feelings", "emotions"],
    "prenatal_care": ["prenatal", "antenatal", "checkup", "ultrasound", "screening", "doctor visit"],
    "labor_birth": ["labor", "contractions", "delivery", "birth", "cesarean", "c-section"],
    "baby_care": ["diaper", "bathing", "umbilical cord", "baby care", "newborn care"],
}

# Stage keywords
STAGE_KEYWORDS = {
    "pregnancy": ["trimester", "pregnancy", "antenatal", "prenatal", "pregnant", "expecting"],
    "postpartum": ["postpartum", "after birth", "postnatal", "postbirth", "new mother"],
    "newborn": ["newborn", "baby", "first weeks", "neonatal", "infant"],
}

# Severity keywords
SEVERITY_KEYWORDS = {
    "urgent": [
        "go to the hospital",
        "emergency",
        "call your doctor immediately",
        "call emergency",
        "seek immediate care",
        "911",
        "life-threatening"
    ],
    "warning": [
        "should see a doctor",
        "talk to a health provider",
        "monitor closely",
        "consult your doctor",
        "medical attention"
    ],
    # default = "info"
}

# High trust domains for quality scoring
HIGH_TRUST_DOMAINS = [
    "who.int",
    "unicef.org",
    "unfpa.org",
    "cdc.gov",
    "nhs.uk",
    "marchofdimes.org",
    "tommys.org",
    "samhsa.gov",
    "mayoclinic.org",
    "acog.org",
    "nih.gov",
    "nimh.nih.gov",
]


def classify_document(text: str) -> Dict[str, any]:
    """
    Classify document by topic, stage, and severity based on keyword matching.
    
    Args:
        text: Cleaned document text
        
    Returns:
        Dict with keys: topic (list), stage (list), severity (str)
    """
    topics: Set[str] = set()
    stages: Set[str] = set()
    severity = "info"
    
    lower_text = text.lower()
    
    # Classify topics
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(keyword in lower_text for keyword in keywords):
            topics.add(topic)
    
    # Classify stage
    for stage, keywords in STAGE_KEYWORDS.items():
        if any(keyword in lower_text for keyword in keywords):
            stages.add(stage)
    
    # Classify severity (most severe wins)
    for sev, keywords in SEVERITY_KEYWORDS.items():
        if any(keyword in lower_text for keyword in keywords):
            severity = sev
            break  # urgent > warning > info
    
    # Defaults
    if not stages:
        stages.add("multi")
    
    if not topics:
        topics.add("general")
    
    return {
        "topic": sorted(topics),
        "stage": sorted(stages),
        "severity": severity,
    }


def compute_quality_score(url: str, origin: str, category: str, text: str) -> tuple[float, str]:
    """
    Compute quality score and label for a document.
    
    Score components:
    - +0.4 if domain in HIGH_TRUST_DOMAINS
    - +0.2 if origin == 'local_file' (curated)
    - +0.2 if len(text) > 2000 characters (substantial content)
    - +0.1 if category is a core maternal health category
    
    Args:
        url: Source URL
        origin: "static_manifest", "extra_url", or "local_file"
        category: Document category
        text: Document text
        
    Returns:
        Tuple of (score: float, label: str)
        - score in [0.0, 1.0]
        - label in {"high", "medium", "low"}
    """
    score = 0.0
    
    # Ensure url is a string
    if not isinstance(url, str):
        url = str(url) if url else ""
    
    # Check domain trust
    if url:
        for domain in HIGH_TRUST_DOMAINS:
            if domain in url.lower():
                score += 0.4
                break
    
    # Check origin
    if origin == "local_file":
        score += 0.2  # Assume curated local files are high quality
    elif origin == "static_manifest":
        score += 0.1  # Manually curated sources
    
    # Check content length
    if len(text) > 2000:
        score += 0.2
    elif len(text) > 1000:
        score += 0.1
    
    # Check category
    core_categories = {
        "maternal_mental_health",
        "pregnancy_mental_health",
        "postpartum_depression",
        "antenatal_care",
        "postnatal_care",
    }
    if category in core_categories:
        score += 0.1
    
    # Clamp to [0, 1]
    score = min(1.0, max(0.0, score))
    
    # Assign label
    if score >= 0.7:
        label = "high"
    elif score >= 0.4:
        label = "medium"
    else:
        label = "low"
    
    return score, label


def classify_and_score_document(text: str, source_metadata: Dict = None) -> Dict:
    """
    Perform complete classification and quality scoring for a document.
    
    Args:
        text: Document text content
        source_metadata: Optional dict with keys: url, origin, category
    
    Returns:
        Dict with classification and quality fields
    """
    if source_metadata is None:
        source_metadata = {}
    
    url = source_metadata.get("url", "")
    origin = source_metadata.get("origin", "")
    category = source_metadata.get("category", "")
    
    classification = classify_document(text)
    quality_score, quality_label = compute_quality_score(url, origin, category, text)
    
    return {
        **classification,
        "quality_score": quality_score,
        "quality_label": quality_label,
    }
