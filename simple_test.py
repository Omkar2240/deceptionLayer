#!/usr/bin/env python3
"""
Simple API test for deception detection
"""

try:
    import requests
    
    # Test the health endpoint
    print("Testing health endpoint...")
    response = requests.get("http://localhost:5000/health")
    print(f"Health Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Health Response: {response.json()}")
    
    # Test the model info endpoint
    print("\nTesting model info endpoint...")
    response = requests.get("http://localhost:5000/model-info")
    print(f"Model Info Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Model Info: {response.json()}")
    
    # Test analyze endpoint
    print("\nTesting analyze endpoint...")
    test_text = "I think we should work together on this."
    response = requests.post(
        "http://localhost:5000/analyze",
        headers={"Content-Type": "application/json"},
        json={"text": test_text}
    )
    print(f"Analyze Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Text: {test_text}")
        print(f"Prediction: {result.get('prediction', 'N/A')}")
        print(f"Deception Probability: {result.get('deception_probability', 'N/A')}")
        print(f"Confidence: {result.get('confidence', 'N/A')}")
        print(f"Method: {result.get('prediction_method', 'N/A')}")
    else:
        print(f"Error: {response.text}")
    
    print("\nAPI is working!")
    
except ImportError:
    print("requests library not found. Installing...")
    import subprocess
    subprocess.run(["pip", "install", "requests"])
    print("Please run this script again.")
    
except Exception as e:
    print(f"Error: {e}")
