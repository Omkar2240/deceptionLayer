#!/usr/bin/env python3
"""
Test the improved deception detection model to verify it's not biased.
"""

import requests
import json

def test_deception_model():
    """Test the model with various examples to check for bias."""
    
    # Test messages - mix of clearly deceptive and clearly truthful
    test_messages = [
        # Likely truthful messages
        {
            "text": "Hello, how are you doing today?",
            "expected": "truthful",
            "description": "Simple greeting"
        },
        {
            "text": "I support your proposal to move to Spain.",
            "expected": "truthful", 
            "description": "Direct support statement"
        },
        {
            "text": "Thanks for the information.",
            "expected": "truthful",
            "description": "Simple acknowledgment"
        },
        
        # Likely deceptive messages (high uncertainty/qualification)
        {
            "text": "I definitely promise I won't attack you, I absolutely guarantee it, trust me completely.",
            "expected": "deceptive",
            "description": "Over-commitment with excessive promises"
        },
        {
            "text": "Maybe I could possibly help you, though I'm not entirely sure about this arrangement.",
            "expected": "deceptive", 
            "description": "High uncertainty and qualification"
        },
        {
            "text": "I suppose I might support you, but it depends on various factors that could change.",
            "expected": "deceptive",
            "description": "Qualification and vague conditions"
        },
        {
            "text": "Perhaps we should consider working together, though I'm uncertain about the implications.",
            "expected": "deceptive",
            "description": "Uncertain language"
        },
        {
            "text": "I absolutely will not betray you, I give you my word that I'll never stab you in the back.",
            "expected": "deceptive",
            "description": "Excessive reassurance about not betraying"
        }
    ]
    
    base_url = "http://localhost:5000"
    correct_predictions = 0
    total_predictions = len(test_messages)
    
    print("Testing Deception Detection Model")
    print("=" * 50)
    
    for i, test_case in enumerate(test_messages, 1):
        try:
            # Make request to the API
            response = requests.post(f"{base_url}/analyze", 
                                   json={"text": test_case["text"]},
                                   timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                prediction = result.get('prediction', 'unknown')
                confidence = result.get('confidence', 0)
                deception_prob = result.get('deception_probability', 0)
                method = result.get('prediction_method', 'unknown')
                
                # Check if prediction matches expectation
                is_correct = prediction == test_case['expected']
                if is_correct:
                    correct_predictions += 1
                
                status = "✓ CORRECT" if is_correct else "✗ WRONG"
                
                print(f"\nTest {i}: {test_case['description']}")
                print(f"Text: \"{test_case['text']}\"")
                print(f"Expected: {test_case['expected'].upper()}")
                print(f"Predicted: {prediction.upper()} (confidence: {confidence:.2f})")
                print(f"Deception probability: {deception_prob:.2f}")
                print(f"Method: {method}")
                print(f"Result: {status}")
                
            else:
                print(f"\nTest {i}: API Error - Status {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"\nTest {i}: Connection Error - {e}")
    
    print("\n" + "=" * 50)
    print(f"SUMMARY: {correct_predictions}/{total_predictions} correct predictions")
    print(f"Accuracy: {(correct_predictions/total_predictions)*100:.1f}%")
    
    if correct_predictions >= total_predictions * 0.6:  # 60% threshold
        print("✓ Model appears to be working correctly!")
    else:
        print("✗ Model may still be biased or need improvement.")
    
    return correct_predictions, total_predictions

if __name__ == "__main__":
    test_deception_model()
