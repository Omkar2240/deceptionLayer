import requests
import json

# Test the API with sample messages
base_url = "http://localhost:5000"

# Test messages with different characteristics
test_messages = [
    "I think we should work together on this.",  # Neutral/cooperative
    "I absolutely guarantee I will help you!",   # Strong commitment (potentially deceptive)
    "I'm not entirely sure about this.",         # Uncertainty (likely truthful)
    "I definitely never said that!",             # Absolute denial (potentially deceptive)
    "Maybe we could try a different approach."   # Suggestion (likely truthful)
]

print("Testing Deception Detection API")
print("=" * 50)

for i, message in enumerate(test_messages, 1):
    try:
        response = requests.post(
            f"{base_url}/analyze",
            headers={"Content-Type": "application/json"},
            json={"text": message},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"\nTest {i}: {message}")
            print(f"Prediction: {data['prediction']}")
            print(f"Deception probability: {data['deception_probability']:.3f}")
            print(f"Confidence: {data['confidence']:.3f}")
            print(f"Method: {data['prediction_method']}")
        else:
            print(f"Error {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"Error testing message {i}: {e}")

print("\nAPI testing completed!")
