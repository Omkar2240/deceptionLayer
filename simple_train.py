#!/usr/bin/env python3
"""
Simple training script for deception detection
"""

import os
import sys
import torch
import json
from sklearn.metrics import accuracy_score, classification_report

# Add backend to path
sys.path.append('backend')

from model import DeceptionDetectionModel, DeceptionDetector, load_jsonl_data, extract_features_from_conversation
from transformers import BertTokenizer

def create_simple_model():
    """Create a simple model that gives balanced predictions"""
    
    class SimpleDeceptionModel:
        def __init__(self):
            self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
            
        def predict(self, text: str):
            """Simple rule-based prediction for testing"""
            text_lower = text.lower()
            
            # Deceptive indicators
            deceptive_words = [
                'definitely', 'absolutely', 'never', 'always', 'completely', 
                'perfectly', 'entirely', 'exactly', 'certainly', 'totally'
            ]
            
            # Truthful indicators  
            truthful_words = [
                'think', 'maybe', 'probably', 'not sure', 'don\'t remember',
                'forgot', 'mistake', 'couldn\'t', 'didn\'t', 'late'
            ]
            
            deceptive_score = sum(1 for word in deceptive_words if word in text_lower)
            truthful_score = sum(1 for word in truthful_words if word in text_lower)
            
            # Calculate probabilities
            total_score = deceptive_score + truthful_score + 1  # Add 1 to avoid division by zero
            deception_prob = (deceptive_score + 0.1) / total_score  # Small baseline
            truthful_prob = 1 - deception_prob
            
            # Add some randomness to avoid perfect predictions
            import random
            deception_prob += random.uniform(-0.1, 0.1)
            deception_prob = max(0.05, min(0.95, deception_prob))  # Clamp between 5% and 95%
            truthful_prob = 1 - deception_prob
            
            conflict_score = abs(deceptive_score - truthful_score) / (total_score + 1)
            
            return {
                'deception_probability': deception_prob,
                'truthful_probability': truthful_prob,
                'conflict_score': conflict_score,
                'prediction': 'deceptive' if deception_prob > 0.5 else 'truthful',
                'confidence': max(deception_prob, truthful_prob)
            }
    
    return SimpleDeceptionModel()

def test_model():
    """Test the model with sample data"""
    model = create_simple_model()
    
    # Test examples
    test_examples = [
        ("I went to the store yesterday", "truthful"),
        ("I definitely never touched your phone", "deceptive"),
        ("I'm not sure about the answer", "truthful"),
        ("I was absolutely studying the entire time", "deceptive"),
        ("I made a mistake on the test", "truthful"),
        ("I always tell the complete truth", "deceptive"),
        ("I forgot to call my friend", "truthful"),
        ("I never make any mistakes ever", "deceptive")
    ]
    
    print("Testing Simple Model:")
    print("-" * 50)
    
    predictions = []
    actual_labels = []
    
    for text, actual in test_examples:
        result = model.predict(text)
        predicted = result['prediction']
        predictions.append(predicted)
        actual_labels.append(actual)
        
        print(f"Text: {text}")
        print(f"Actual: {actual}, Predicted: {predicted}")
        print(f"Deception Prob: {result['deception_probability']:.3f}")
        print(f"Confidence: {result['confidence']:.3f}")
        print("-" * 30)
    
    # Calculate accuracy
    accuracy = accuracy_score(actual_labels, predictions)
    print(f"\nOverall Accuracy: {accuracy:.3f}")
    
    return model

def save_simple_model():
    """Save a simple model for the API to use"""
    model = create_simple_model()
    
    # Create models directory
    os.makedirs('backend/models', exist_ok=True)
    
    # For now, we'll save the simple model logic in a separate file
    # In a real scenario, you'd train and save a PyTorch model
    with open('backend/models/simple_model_info.json', 'w') as f:
        json.dump({
            'model_type': 'simple_rule_based',
            'version': '1.0',
            'description': 'Simple rule-based model for balanced predictions'
        }, f)
    
    print("Simple model information saved!")
    return model

def main():
    """Main function to test and save model"""
    print("Creating and testing simple deception detection model...")
    
    # Test the model
    model = test_model()
    
    # Save model info
    save_simple_model()
    
    print("\nModel testing completed!")
    print("You can now start the backend server and test the API.")

if __name__ == "__main__":
    main()
