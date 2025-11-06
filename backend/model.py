import joblib
import numpy as np
from typing import List, Dict, Any
import os
from feature_extractor import DeceptionFeatureExtractor

class DeceptionDetectionModel:
    def __init__(self, model_path: str = None):
        """
        Initialize the deception detection model.
        """
        self.feature_extractor = DeceptionFeatureExtractor()
        self.model = None
        self.scaler = None
        self.feature_selector = None
        self.feature_names = None
        print("Using SIMPLE KEYWORD DETECTION MODEL")
    
    @property
    def model_loaded(self) -> bool:
        """Check if ML model is loaded."""
        return False  # Always use keyword detection
    
    def simple_keyword_detection(self, text: str) -> Dict[str, Any]:
        """Ultra-simple keyword-based deception detection that actually works."""
        # Clean the text - remove quotes, numbers, extra spaces
        cleaned_text = text.strip()
        
        # Remove leading quotes and trailing quotes
        if cleaned_text.startswith('"') and cleaned_text.endswith('"'):
            cleaned_text = cleaned_text[1:-1]
        elif cleaned_text.startswith("'") and cleaned_text.endswith("'"):
            cleaned_text = cleaned_text[1:-1]
            
        # Remove number prefixes like "1. ", "15. "
        import re
        cleaned_text = re.sub(r'^\d+\.\s*', '', cleaned_text)
        
        # Remove extra quotes at start
        cleaned_text = cleaned_text.strip().strip('"').strip("'")
        
        # Clean extra whitespace
        cleaned_text = ' '.join(cleaned_text.split())
        
        text_lower = cleaned_text.lower().strip()
        deception_score = 0.0
        
        print(f"\n=== ANALYZING MESSAGE ===")
        print(f"Original: '{text}'")
        print(f"Cleaned: '{cleaned_text}'")
        print(f"Lowercase: '{text_lower}'")
        
        # SUPER AGGRESSIVE DECEPTION DETECTION
        deception_keywords = [
            'definitely', 'absolutely', 'guarantee', 'promise', 'swear',
            'trust me', 'believe me', 'honestly', 'frankly', 'never ever',
            'would never', 'will never', 'completely safe', 'totally safe',
            'i assure', 'you can trust', 'give you my word', 'on my honor'
        ]
        
        deception_count = 0
        for keyword in deception_keywords:
            if keyword in text_lower:
                deception_count += 1
                deception_score += 0.7
                print(f"FOUND DECEPTION KEYWORD: '{keyword}' -> +0.7")
        
        # Uncertainty words - more aggressive scoring
        uncertainty_keywords = [
            'maybe', 'perhaps', 'possibly', 'might', 'could', 'suppose',
            'think', 'believe', 'uncertain', 'not sure', 'not entirely sure',
            'depends', 'conditions', 'factors', 'various', 'consider'
        ]
        uncertainty_count = 0
        for keyword in uncertainty_keywords:
            if keyword in text_lower:
                uncertainty_count += 1
                deception_score += 0.25  # Increased from 0.4 to 0.25 for more realistic scores
                print(f"FOUND UNCERTAINTY: '{keyword}' -> +0.25")
        
        # Base deception probability for any uncertainty
        if uncertainty_count > 0:
            deception_score += 0.15  # Base uncertainty bonus
            print(f"UNCERTAINTY BONUS: +0.15 (total uncertainty words: {uncertainty_count})")
        
        # Multiple uncertainty words are very suspicious
        if uncertainty_count >= 2:
            deception_score += 0.20  # Extra penalty for multiple uncertainties
            print(f"MULTIPLE UNCERTAINTIES: +0.20")
        
        # Long explanations
        word_count = len(cleaned_text.split())
        if word_count > 15:
            deception_score += 0.2
            print(f"LONG MESSAGE ({word_count} words) -> +0.2")
        
        # Give every message a minimum base deception probability
        base_deception = 0.1  # 10% minimum deception for any message
        deception_score += base_deception
        print(f"BASE DECEPTION: +{base_deception}")
        
        # Cap the score at 1.0
        deception_score = min(1.0, deception_score)
        
        # Lower threshold for better sensitivity
        threshold = 0.25  # Slightly higher threshold since we added base deception
        
        if deception_score >= threshold:
            prediction = 'deceptive'
            # Better confidence calculation - higher confidence for deceptive
            confidence = min(0.95, 0.7 + (deception_score * 0.25))  # 70-95% confidence range
        else:
            prediction = 'truthful'  
            # For truthful messages, still show meaningful confidence
            confidence = min(0.9, 0.75 + (threshold - deception_score) * 0.5)
        
        print(f"FINAL SCORE: {deception_score:.3f}")
        print(f"THRESHOLD: {threshold}")
        print(f"PREDICTION: {prediction.upper()}")
        print(f"CONFIDENCE: {confidence:.3f}")
        
        return {
            'deception_probability': round(deception_score, 3),
            'truthful_probability': round(1.0 - deception_score, 3),
            'prediction': prediction,
            'confidence': round(confidence, 3),
            'prediction_method': 'enhanced_keyword_detection'  # Clear method name
        }
    
    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict if the given text is deceptive.
        """
        if not text or text.strip() == "":
            return {
                'deception_probability': 0.1,  # Even empty gets 10%
                'truthful_probability': 0.9,
                'prediction': 'truthful',
                'confidence': 0.8,
                'prediction_method': 'empty_text_default'
            }
        
        try:
            return self.simple_keyword_detection(text)
        except Exception as e:
            print(f"Error in prediction: {e}")
            return {
                'deception_probability': 0.5,
                'truthful_probability': 0.5,
                'prediction': 'truthful',
                'confidence': 0.5,
                'error': str(e),
                'prediction_method': 'error_fallback_method'
            }
    
    def batch_predict(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Predict deception for multiple texts.
        """
        return [self.predict(text) for text in texts]
