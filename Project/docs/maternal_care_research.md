## Maternal Care Research Highlights

This note captures recent peer-reviewed work relevant to practical family support, maternal mental health, and digitally assisted interventions. Use these references to guide dataset augmentation, RAG enrichment, and content validation.

### Key Studies

- **Integrating AI predictive analytics with naturopathic and yoga-based interventions** (Scientific Reports, 2025, DOI: [10.1038/s41598-025-07885-8](https://www.semanticscholar.org/paper/c5473cc9ae4e070ffa02051188e9cf7819d1fc3e))  
  Highlights a preventative model that combines AI risk scoring with complementary care plans to improve maternal mental health and pregnancy outcomes. Useful for framing proactive coaching prompts and for feature selection when expanding training datasets with physiological context.

- **Effectiveness of Nursing Interventions in Promoting Maternal Mental Health During the Postpartum Period** (Journal of Psychosocial Nursing and Mental Health Services, 2025, DOI: [10.3928/02793695-20250415-01](https://www.semanticscholar.org/paper/92aa67a3b8fa00d74ddca8d8340d5a99cdd896f7))  
  Demonstrates that structured nurse-led follow-ups and family-inclusive counselling improve postpartum wellbeing. Supplies concrete intervention language for RAG passages and intent labels around “practical help from family.”

- **Maternal mental health and social support from online communities during pregnancy** (Health & Social Care in the Community, 2022, DOI: [10.1111/hsc.14075](https://doi.org/10.1111/hsc.14075))  
  Analyses how peer discussion boards deliver informational and emotional support. Provides real-world message patterns that can be mirrored in synthetic training data for intent, sentiment, and suggestion phrasing.

- **Community health workers can help South African women with perinatal depression** (2019, DOI: [10.64628/aaj.rdt4799pn](https://doi.org/10.64628/aaj.rdt4799pn))  
  Documents tangible household-level assistance (childcare rotation, reminders for clinic visits) that reduced depressive symptoms. Anchor these actions when enriching suggestion templates or annotating “practical support” intents.

- **Guided web app intervention for reducing symptoms of depression in postpartum women** (Internet Interventions, 2024, DOI: [10.1016/j.invent.2024.100744](https://doi.org/10.1016/j.invent.2024.100744))  
  Evaluates a digital self-help program with asynchronous coaching. Offers validated activity sequences that can become high-quality RAG snippets or labelled examples for coping-strategy recommendations.

### How to Use These References

1. **Dataset Expansion**: Annotate or synthesize dialogues that reflect the interventions and coping strategies described in the papers. Merge them into `maternal_health_conversations.csv` augmentation scripts before running `process_datasets.py`.
2. **RAG Enrichment**: Convert study highlights into concise, citation-backed bullet points inside `backend/app/data/documents/` so the assistant can surface evidence-based guidance.
3. **Evaluation Benchmarks**: Derive scenario-based test prompts (e.g., “postpartum check-in with nurse visit scheduled”) to verify that updated models recommend practical, family-inclusive support instead of escalating risk unnecessarily.
