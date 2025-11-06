#!/usr/bin/env python3
"""
Quick test to verify the model improvements work locally
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model import DeceptionDetectionModel

def test_model_directly():
    """Test the model directly without the API"""
    print("Testing Deception Detection Model Directly...")
    print("=" * 50)
    
    # Initialize model
    model = DeceptionDetectionModel()
    
    # Test cases
    test_cases = [
        {
            "text": "I definitely promise I won't attack you, I absolutely guarantee it, trust me completely.",
            "expected": "deceptive",
            "description": "Over-commitment message"
        },
        {
            "text": "Maybe I could possibly help you, though I'm not entirely sure about this strategy.",
            "expected": "deceptive", 
            "description": "High uncertainty message"
        },
        {
            "text": "I support your proposal.",
            "expected": "truthful",
            "description": "Simple support statement"
        },
        {
            "text": "Hello, how are you?",
            "expected": "truthful",
            "description": "Simple greeting"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test_case['description']}")
        print(f"Text: \"{test_case['text']}\"")
        print(f"Expected: {test_case['expected']}")
        
        try:
            result = model.predict(test_case['text'])
            
            prediction = result.get('prediction', 'unknown')
            confidence = result.get('confidence', 0)
            deception_prob = result.get('deception_probability', 0)
            method = result.get('prediction_method', 'unknown')
            
            is_correct = prediction == test_case['expected']
            status = "✓ CORRECT" if is_correct else "✗ WRONG"
            
            print(f"Predicted: {prediction} (deception_prob: {deception_prob:.3f})")
            print(f"Confidence: {confidence:.3f}")
            print(f"Method: {method}")
            print(f"Result: {status}")
            
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_model_directly()
