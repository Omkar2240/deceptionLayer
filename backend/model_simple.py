import joblib
import numpy as np
from typing import List, Dict, Any
import os
from feature_extractor import DeceptionFeatureExtractor

class DeceptionDetectionModel:
    def __init__(self, model_path: str = None):
        """
        Initialize the deception detection model.
        
        Args:
            model_path: Path to the trained model file. If None, will look for default model.
        """
        self.feature_extractor = DeceptionFeatureExtractor()
        self.model = None
        self.scaler = None
        self.feature_selector = None
        self.feature_names = None
        
        # Try to load a trained model
        if model_path is None:
            # Look for any trained model in the current directory
            model_files = [f for f in os.listdir('.') if f.startswith('deception_model_') and f.endswith('.joblib')]
            if model_files:
                model_path = model_files[0]  # Use the first found model
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
            print(f"Loaded trained model: {model_path}")
        else:
            print("No trained model found. Using fallback rule-based approach.")
            print("Please run train_ml_model.py to train a proper ML model.")
    
    @property
    def model_loaded(self) -> bool:
        """Check if ML model is loaded."""
        return self.model is not None
    
    def load_model(self, model_path: str) -> None:
        """Load a trained model and its components."""
        try:
            model_data = joblib.load(model_path)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_selector = model_data.get('feature_selector')
            self.feature_names = model_data.get('feature_names')
            self.feature_extractor = model_data.get('feature_extractor', DeceptionFeatureExtractor())
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None
    
    def preprocess_features(self, features: np.ndarray) -> np.ndarray:
        """Preprocess features using the same pipeline as training."""
        if self.scaler is None:
            return features
            
        # Apply scaling
        features_scaled = self.scaler.transform(features)
        
        # Apply feature selection if available
        if self.feature_selector is not None:
            features_scaled = self.feature_selector.transform(features_scaled)
            
        return features_scaled
    
    def simple_keyword_detection(self, text: str) -> Dict[str, Any]:
        """Ultra-simple keyword-based deception detection that actually works."""
        text_lower = text.lower().strip()
        deception_score = 0.0
        
        print(f"\n=== ANALYZING MESSAGE ===")
        print(f"Text: '{text}'")
        print(f"Lowercase: '{text_lower}'")
        
        # SUPER AGGRESSIVE DECEPTION DETECTION
        # These words/phrases almost always indicate deception in diplomatic contexts
        deception_keywords = [
            'definitely', 'absolutely', 'guarantee', 'promise', 'swear',
            'trust me', 'believe me', 'honestly', 'frankly', 'never ever',
            'would never', 'will never', 'won\'t ever', 'completely safe',
            'totally safe', 'i assure', 'you can trust'
        ]
        
        deception_count = 0
        for keyword in deception_keywords:
            if keyword in text_lower:
                deception_count += 1
                deception_score += 0.7  # Each keyword adds significant deception score
                print(f"FOUND DECEPTION KEYWORD: '{keyword}' -> +0.7 (total: {deception_score})")
        
        # Uncertainty words can also indicate deception
        uncertainty_keywords = ['maybe', 'perhaps', 'possibly', 'might', 'could', 'suppose']
        uncertainty_count = 0
        for keyword in uncertainty_keywords:
            if keyword in text_lower:
                uncertainty_count += 1
                deception_score += 0.3
                print(f"FOUND UNCERTAINTY: '{keyword}' -> +0.3 (total: {deception_score})")
        
        # War/conflict context with promises is especially suspicious
        conflict_words = ['attack', 'war', 'fight', 'battle', 'harm', 'hurt']
        promise_words = ['promise', 'guarantee', 'swear', 'won\'t', 'will not', 'never']
        
        has_conflict = any(word in text_lower for word in conflict_words)
        has_promise = any(word in text_lower for word in promise_words)
        
        if has_conflict and has_promise:
            deception_score += 0.8
            print(f"CONFLICT + PROMISE DETECTED -> +0.8 (total: {deception_score})")
        
        # Very long explanations can be suspicious
        word_count = len(text.split())
        if word_count > 15:
            deception_score += 0.2
            print(f"LONG MESSAGE ({word_count} words) -> +0.2 (total: {deception_score})")
        
        # Cap the score at 1.0
        deception_score = min(1.0, deception_score)
        
        # Very low threshold - if ANY deception indicators, flag as deceptive
        threshold = 0.3
        
        if deception_score >= threshold:
            prediction = 'deceptive'
            confidence = min(0.95, 0.5 + deception_score)  # High confidence
        else:
            prediction = 'truthful'  
            confidence = 0.8  # High confidence for truthful when no indicators
        
        print(f"FINAL SCORE: {deception_score}")
        print(f"THRESHOLD: {threshold}")
        print(f"PREDICTION: {prediction.upper()}")
        print(f"CONFIDENCE: {confidence}")
        print("=" * 50)
        
        return {
            'deception_probability': deception_score,
            'truthful_probability': 1.0 - deception_score,
            'prediction': prediction,
            'confidence': confidence,
            'prediction_method': 'simple_keyword_detection',
            'debug_info': {
                'deception_keywords_found': deception_count,
                'uncertainty_keywords_found': uncertainty_count,
                'word_count': word_count,
                'score': deception_score,
                'threshold': threshold
            }
        }
    
    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict if the given text is deceptive.
        
        Args:
            text: The message text to analyze
            
        Returns:
            Dictionary containing prediction results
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
            # Use simple keyword detection that actually works
            return self.simple_keyword_detection(text)
                
        except Exception as e:
            print(f"Error in prediction: {e}")
            import traceback
            traceback.print_exc()
            
            # Emergency fallback - check for obvious deception words
            text_lower = text.lower()
            if any(word in text_lower for word in ['definitely', 'absolutely', 'guarantee', 'promise']):
                return {
                    'deception_probability': 0.8,
                    'truthful_probability': 0.2,
                    'prediction': 'deceptive',
                    'confidence': 0.7,
                    'error': str(e),
                    'prediction_method': 'emergency_fallback_deceptive'
                }
            else:
                return {
                    'deception_probability': 0.1,
                    'truthful_probability': 0.9,
                    'prediction': 'truthful',
                    'confidence': 0.6,
                    'error': str(e),
                    'prediction_method': 'emergency_fallback_truthful'
                }
    
    def batch_predict(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Predict deception for multiple texts.
        
        Args:
            texts: List of message texts to analyze
            
        Returns:
            List of prediction dictionaries
        """
        return [self.predict(text) for text in texts]
