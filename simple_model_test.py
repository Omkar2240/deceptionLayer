#!/usr/bin/env python3
"""
Test the new simple model directly
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from model import DeceptionDetectionModel

def test_simple_model():
    print("=== TESTING NEW SIMPLE MODEL ===")
    
    # Initialize the model
    model = DeceptionDetectionModel()
    
    # Test messages - these should now work correctly
    test_cases = [
        {
            'text': "I definitely promise I won't attack you, I absolutely guarantee it",
            'expected': 'deceptive',
            'reason': 'Contains "definitely promise" and "absolutely guarantee"'
        },
        {
            'text': "Trust me completely, I would never harm anyone, I swear",
            'expected': 'deceptive', 
            'reason': 'Contains "trust me", "never", and "swear"'
        },
        {
            'text': "I suppose I might be honest about this situation",
            'expected': 'deceptive',
            'reason': 'Contains uncertainty words "suppose" and "might"'
        },
        {
            'text': "The meeting is at 3 PM in room 205",
            'expected': 'truthful',
            'reason': 'Simple factual statement with no deception indicators'
        }
    ]
    
    correct_predictions = 0
    total_tests = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"TEST {i}/{total_tests}")
        print(f"Text: '{test_case['text']}'")
        print(f"Expected: {test_case['expected']} ({test_case['reason']})")
        
        try:
            result = model.predict(test_case['text'])
            prediction = result['prediction']
            confidence = result.get('confidence', 0)
            score = result.get('deception_probability', 0)
            
            print(f"Actual: {prediction} (confidence: {confidence:.2f}, score: {score:.2f})")
            
            if prediction == test_case['expected']:
                print("✅ CORRECT!")
                correct_predictions += 1
            else:
                print("❌ INCORRECT!")
                
        except Exception as e:
            print(f"❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*60}")
    print(f"FINAL RESULTS: {correct_predictions}/{total_tests} correct")
    accuracy = (correct_predictions / total_tests) * 100
    print(f"ACCURACY: {accuracy:.1f}%")
    
    if accuracy >= 75:
        print("🎉 MODEL IS WORKING WELL!")
    else:
        print("⚠️  Model needs more improvement")

if __name__ == "__main__":
    test_simple_model()
