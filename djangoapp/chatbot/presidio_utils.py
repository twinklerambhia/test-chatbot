# # chatbot/presidio_utils.py

# from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
# from presidio_anonymizer import AnonymizerEngine
# import re

# analyzer = AnalyzerEngine()
# anonymizer = AnonymizerEngine()

# # Add custom recognizer for email
# email_pattern = Pattern(name="EMAIL", regex=r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", score=1.0)
# email_recognizer = PatternRecognizer(supported_entity="EMAIL", patterns=[email_pattern])
# analyzer.registry.add_recognizer(email_recognizer)

# def mask_pii(text):
#     results = analyzer.analyze(text=text, entities=["PERSON", "EMAIL"], language='en')
#     anonymized_result = anonymizer.anonymize(text=text, analyzer_results=results)
#     return anonymized_result.text, results

# def unmask_pii(masked_text, original_entities):
#     for entity in original_entities:
#         if entity.entity_type in ["PERSON", "EMAIL"]:
#             masked = f"<{entity.entity_type.lower()}>"
#             masked_text = masked_text.replace(masked, entity.original_text)
#     return masked_text


from presidio_analyzer import AnalyzerEngine, RecognizerResult, PatternRecognizer, Pattern
from presidio_anonymizer import AnonymizerEngine
import re

analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

# ✅ Custom recognizer for Gmail
email_pattern = Pattern(name="gmail_pattern", regex=r"[A-Za-z0-9._%+-]+@gmail\.com", score=1.0)
email_recognizer = PatternRecognizer(
    supported_entity="EMAIL_ADDRESS",
    patterns=[email_pattern]
)

analyzer.registry.add_recognizer(email_recognizer)

def mask_pii(text):
    results = analyzer.analyze(text=text, entities=["PERSON", "EMAIL_ADDRESS"], language="en")

    # Store original values
    original_entities = []
    anonymized_text = text

    for r in sorted(results, key=lambda x: x.start, reverse=True):
        original_text = text[r.start:r.end]
        replacement = f"<{r.entity_type}>"
        anonymized_text = anonymized_text[:r.start] + replacement + anonymized_text[r.end:]
        original_entities.append({
            "entity_type": r.entity_type,
            "text": original_text,
            "replacement": replacement,
            "start": r.start,
            "end": r.end
        })

    return anonymized_text, original_entities


def unmask_pii(text, original_entities):
    unmasked_text = text
    # Sort by start so replacements happen left to right
    for entity in sorted(original_entities, key=lambda x: x["start"]):
        unmasked_text = unmasked_text.replace(entity["replacement"], entity["text"], 1)
    return unmasked_text
