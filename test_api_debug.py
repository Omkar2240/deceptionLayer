import requests
import json

def test_api():
    print("=== TESTING DECEPTION API ===")
    
    base_url = "http://localhost:5000"
    
    # Test messages - should detect deception in first two
    test_messages = [
        "I definitely promise I won't attack you, I absolutely guarantee it",
        "Trust me completely, I would never harm anyone, I swear",
        "I think maybe I could help you with that task",
        "The meeting is scheduled for 3 PM tomorrow"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n--- Test {i} ---")
        print(f"Message: '{message}'")
        
        try:
            response = requests.post(
                f"{base_url}/analyze",
                json={"text": message},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"Response: {json.dumps(result, indent=2)}")
                
                prediction = result.get('prediction', 'unknown')
                confidence = result.get('confidence', 0)
                
                if prediction == 'truthful':
                    print("⚠️  WARNING: Predicted as truthful")
                else:
                    print("✅ Correctly identified as deceptive")
                    
            else:
                print(f"❌ Error: {response.status_code}")
                print(response.text)
                
        except Exception as e:
            print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_api()
