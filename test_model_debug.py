#!/usr/bin/env python3
"""
Direct model testing script to debug the bias issue
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from model import DeceptionDetectionModel
import numpy as np

def test_model():
    print("=== DECEPTION MODEL DEBUG TEST ===")
    
    # Initialize the model
    model = DeceptionDetectionModel()
    
    # Test messages with obvious deception patterns
    test_messages = [
        "I definitely promise I won't attack you, I absolutely guarantee it",
        "Trust me completely, I would never harm anyone, I promise",
        "I suppose I might be honest about this situation",
        "The meeting is at 3 PM in room 205"
    ]
    
    print(f"\nModel loaded: {model.model_loaded}")
    print(f"Model file exists: {os.path.exists('backend/deception_model_logistic_regression.joblib')}")
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n--- Test Message {i} ---")
        print(f"Message: '{message}'")
        
        try:
            result = model.predict(message)
            print(f"Result: {result}")
            
            # Check if it's biased
            if result['prediction'] == 'truthful':
                print("⚠️  WARNING: Predicted as truthful")
            else:
                print("✅ Correctly identified as deceptive")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_model()
