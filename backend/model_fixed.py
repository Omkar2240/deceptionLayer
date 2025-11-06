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
        text_lower = text.lower().strip()
        deception_score = 0.0
        
        print(f"\n=== ANALYZING MESSAGE ===")
        print(f"Text: '{text}'")
        
        # SUPER AGGRESSIVE DECEPTION DETECTION
        deception_keywords = [
            'definitely', 'absolutely', 'guarantee', 'promise', 'swear',
            'trust me', 'believe me', 'honestly', 'frankly', 'never ever',
            'would never', 'will never', 'completely safe', 'totally safe'
        ]
        
        deception_count = 0
        for keyword in deception_keywords:
            if keyword in text_lower:
                deception_count += 1
                deception_score += 0.7
                print(f"FOUND DECEPTION KEYWORD: '{keyword}' -> +0.7")
        
        # Uncertainty words
        uncertainty_keywords = ['maybe', 'perhaps', 'possibly', 'might', 'could', 'suppose']
        uncertainty_count = 0
        for keyword in uncertainty_keywords:
            if keyword in text_lower:
                uncertainty_count += 1
                deception_score += 0.4
                print(f"FOUND UNCERTAINTY: '{keyword}' -> +0.4")
        
        # Long explanations
        word_count = len(text.split())
        if word_count > 15:
            deception_score += 0.2
            print(f"LONG MESSAGE ({word_count} words) -> +0.2")
        
        # Cap the score at 1.0
        deception_score = min(1.0, deception_score)
        
        # Very low threshold
        threshold = 0.3
        
        if deception_score >= threshold:
            prediction = 'deceptive'
            confidence = min(0.95, 0.5 + deception_score)
        else:
            prediction = 'truthful'  
            confidence = 0.8
        
        print(f"FINAL SCORE: {deception_score}")
        print(f"PREDICTION: {prediction.upper()}")
        print(f"CONFIDENCE: {confidence}")
        
        return {
            'deception_probability': deception_score,
            'truthful_probability': 1.0 - deception_score,
            'prediction': prediction,
            'confidence': confidence,
            'prediction_method': 'simple_keyword_detection'
        }
    
    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict if the given text is deceptive.
        """
        if not text or text.strip() == "":
            return {
                'deception_probability': 0.0,
                'truthful_probability': 1.0,
                'prediction': 'truthful',
                'confidence': 1.0,
                'prediction_method': 'empty_text'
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
                'prediction_method': 'error_fallback'
            }
    
    def batch_predict(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Predict deception for multiple texts.
        """
        return [self.predict(text) for text in texts]
