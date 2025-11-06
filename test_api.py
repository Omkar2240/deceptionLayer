#!/usr/bin/env python3
"""
Test script for the deception detection API
"""

import requests
import json

def test_api():
    """Test the deception detection API endpoints"""
    base_url = "http://localhost:5000"
    
    print("Testing Deception Detection API")
    print("=" * 40)
    
    # Test health endpoint
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test model info endpoint
    print("\n2. Testing model info endpoint...")
    try:
        response = requests.get(f"{base_url}/model-info")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Model loaded: {data.get('model_loaded')}")
        print(f"Model type: {data.get('model_type')}")
        print(f"Feature count: {data.get('feature_count')}")
        print(f"Prediction method: {data.get('prediction_method')}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test single text analysis
    print("\n3. Testing single text analysis...")
    test_messages = [
        "I definitely never told any lies in my entire life, I promise you!",
        "I think I might have made a mistake, I'm not entirely sure what happened.",
        "We should probably work together on this strategy.",
        "I absolutely guarantee that I will support you, no matter what happens.",
        "Maybe we could consider a different approach to this problem."
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n  Test {i}: {message[:50]}...")
        try:
            response = requests.post(
                f"{base_url}/analyze",
                headers={"Content-Type": "application/json"},
                json={"text": message}
            )
            if response.status_code == 200:
                data = response.json()
                print(f"  Prediction: {data['prediction']}")
                print(f"  Deception probability: {data['deception_probability']:.3f}")
                print(f"  Confidence: {data['confidence']:.3f}")
                print(f"  Method: {data['prediction_method']}")
            else:
                print(f"  Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"  Error: {e}")
    
    # Test batch analysis
    print("\n4. Testing batch analysis...")
    try:
        response = requests.post(
            f"{base_url}/batch-analyze",
            headers={"Content-Type": "application/json"},
            json={"texts": test_messages[:3]}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"  Analyzed {data['summary']['total_analyzed']} messages")
            print(f"  Deceptive: {data['summary']['deceptive_count']}")
            print(f"  Truthful: {data['summary']['truthful_count']}")
        else:
            print(f"  Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n" + "=" * 40)
    print("API testing completed!")

if __name__ == "__main__":
    test_api()
