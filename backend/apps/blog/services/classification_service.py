"""
AI-powered comment classification service.

This service provides multiple classification strategies:
1. Rule-based classification (fast, reliable baseline)
2. ML-based classification (optional, using HuggingFace or OpenAI)
"""

import re
import logging
from typing import Dict, Tuple
from django.conf import settings

logger = logging.getLogger(__name__)


# Toxic keywords and patterns for rule-based classification
TOXIC_KEYWORDS = [
    "spam", "viagra", "casino", "porn", "xxx", "click here",
    "buy now", "limited offer", "act now", "urgent",
    # Add more patterns as needed
]

HARASSMENT_KEYWORDS = [
    "hate", "kill", "die", "stupid", "idiot", "moron", "dumb", "loser",
    "terrible", "awful", "horrible", "worst", "sucks", "trash", "garbage"
]

PROFANITY_PATTERNS = [
    r"\b(f[u*]ck|sh[i*]t|b[i*]tch|d[a*]mn|hell|crap|ass)\b",
]


def rule_based_classify(text: str) -> Tuple[str, float]:
    """
    Rule-based classification using keyword matching and pattern detection.
    
    Args:
        text: Comment text to classify
        
    Returns:
        Tuple of (classification_result, confidence_score)
        - classification_result: "safe" or "needs_review"
        - confidence_score: Float between 0 and 1
    """
    text_lower = text.lower()
    score = 0.0
    
    # Check for toxic keywords (spam-related)
    toxic_count = 0
    for keyword in TOXIC_KEYWORDS:
        if keyword in text_lower:
            toxic_count += 1
            score += 0.25
    
    # Check for harassment keywords
    harassment_count = 0
    for keyword in HARASSMENT_KEYWORDS:
        if re.search(r'\b' + keyword + r'\b', text_lower):
            harassment_count += 1
            score += 0.3
    
    # Check for profanity patterns
    for pattern in PROFANITY_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            score += 0.4
    
    # Check for excessive caps (SHOUTING)
    letters_only = [c for c in text if c.isalpha()]
    if len(letters_only) > 10:
        caps_ratio = sum(1 for c in letters_only if c.isupper()) / len(letters_only)
        if caps_ratio > 0.6:
            score += 0.3
        elif caps_ratio > 0.4:
            score += 0.2
    
    # Check for excessive punctuation (multiple exclamation/question marks)
    excessive_punct = len(re.findall(r'[!?]{2,}', text))
    if excessive_punct > 0:
        score += 0.2 * excessive_punct
    
    # Check for very short comments (potential spam)
    if len(text.strip()) < 10:
        score += 0.2
    
    # Normalize score
    score = min(score, 1.0)
    
    # Log the scoring breakdown for debugging
    logger.debug(
        f"Classification score breakdown: "
        f"toxic_keywords={toxic_count}, "
        f"harassment_keywords={harassment_count}, "
        f"total_score={score:.2f}"
    )
    
    # Classification threshold (lowered to 0.45 for better sensitivity)
    if score >= 0.45:
        return "needs_review", min(score + 0.2, 1.0)  # Boost confidence for flagged content
    else:
        return "safe", max(1.0 - score, 0.5)  # Ensure minimum 50% confidence for safe content


def ml_classify_huggingface(text: str) -> Tuple[str, float]:
    """
    ML-based classification using HuggingFace transformers.
    
    Uses a pretrained text classification model for toxicity detection.
    
    Args:
        text: Comment text to classify
        
    Returns:
        Tuple of (classification_result, confidence_score)
    """
    try:
        from transformers import pipeline
        
        # Initialize the classifier (cached after first call)
        if not hasattr(ml_classify_huggingface, 'classifier'):
            logger.info("Loading HuggingFace toxicity classifier...")
            ml_classify_huggingface.classifier = pipeline(
                "text-classification",
                model="unitary/toxic-bert",
                top_k=1
            )
        
        # Classify the text
        result = ml_classify_huggingface.classifier(text[:512])[0]  # Limit to 512 chars
        
        label = result['label'].lower()
        confidence = float(result['score'])
        
        # Map model labels to our classification
        if label == 'toxic' or confidence > 0.7:
            return "needs_review", confidence
        else:
            return "safe", confidence
            
    except ImportError:
        logger.warning("HuggingFace transformers not installed. Falling back to rule-based.")
        return rule_based_classify(text)
    except Exception as e:
        logger.error(f"ML classification error: {e}. Falling back to rule-based.")
        return rule_based_classify(text)


def ml_classify_openai(text: str) -> Tuple[str, float]:
    """
    ML-based classification using OpenAI API.
    
    Uses OpenAI's Moderation API for sophisticated content moderation.
    This is a production-ready solution that detects:
    - Hate speech
    - Harassment
    - Self-harm content
    - Sexual content
    - Violence
    - And more...
    
    Args:
        text: Comment text to classify
        
    Returns:
        Tuple of (classification_result, confidence_score)
    """
    try:
        from openai import OpenAI
        
        api_key = getattr(settings, 'OPENAI_API_KEY', None)
        if not api_key:
            logger.warning("OpenAI API key not configured. Falling back to rule-based.")
            return rule_based_classify(text)
        
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
        
        # Use OpenAI moderation API (highly optimized for content moderation)
        response = client.moderations.create(input=text)
        result = response.results[0]
        
        # Check if content is flagged
        if result.flagged:
            # Get the highest category score as confidence
            scores = result.category_scores
            confidence = max([
                scores.hate,
                scores.harassment,
                scores.self_harm,
                scores.sexual,
                scores.violence,
            ])
            logger.info(f"OpenAI flagged content with confidence: {confidence:.2f}")
            return "needs_review", min(confidence + 0.1, 1.0)  # Boost confidence slightly
        else:
            # Calculate confidence for safe content
            scores = result.category_scores
            max_score = max([
                scores.hate,
                scores.harassment,
                scores.self_harm,
                scores.sexual,
                scores.violence,
            ])
            confidence = 1.0 - max_score
            logger.info(f"OpenAI classified as safe with confidence: {confidence:.2f}")
            return "safe", max(confidence, 0.5)  # Ensure minimum 50% confidence
            
    except ImportError:
        logger.warning("OpenAI library not installed. Install with: pip install openai")
        logger.warning("Falling back to rule-based classification.")
        return rule_based_classify(text)
    except Exception as e:
        logger.error(f"OpenAI classification error: {e}")
        logger.warning("Falling back to rule-based classification.")
        return rule_based_classify(text)


def classify_comment(text: str, method: str = "rule_based") -> Dict[str, any]:
    """
    Classify a comment using the specified method.
    
    This is the main entry point for comment classification.
    
    Args:
        text: Comment text to classify
        method: Classification method - "rule_based", "ml_huggingface", or "ml_openai"
        
    Returns:
        Dict with classification results:
        {
            "classification": "safe" or "needs_review",
            "confidence": float (0-1),
            "flagged": bool,
            "method": str
        }
    """
    logger.info(f"Classifying comment using method: {method}")
    
    # Select classification method
    if method == "ml_huggingface":
        classification, confidence = ml_classify_huggingface(text)
    elif method == "ml_openai":
        classification, confidence = ml_classify_openai(text)
    else:  # Default to rule-based
        classification, confidence = rule_based_classify(text)
    
    # Determine if comment should be flagged
    flagged = classification == "needs_review"
    
    logger.info(
        f"Classification result: {classification} "
        f"(confidence: {confidence:.2f}, flagged: {flagged})"
    )
    
    return {
        "classification": classification,
        "confidence": confidence,
        "flagged": flagged,
        "method": method,
    }
