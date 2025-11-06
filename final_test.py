#!/usr/bin/env python3
"""
Test the new simple model directly
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from model import DeceptionDetectionModel

def test_deception_system():
    """Test the complete deception detection system"""
    base_url = "http://localhost:5000"
    
    print("🔍 Testing Complete Deception Detection System")
    print("=" * 60)
    
    # 1. Test health endpoint
    print("\n1. ✅ Testing System Health...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            health_data = response.json()
            print(f"   Response: {health_data['status']}")
        else:
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Health check failed: {e}")
        return False
    
    # 2. Test model info
    print("\n2. 🤖 Testing Model Information...")
    try:
        response = requests.get(f"{base_url}/model-info", timeout=5)
        if response.status_code == 200:
            model_info = response.json()
            print(f"   Model Loaded: {model_info.get('model_loaded', 'Unknown')}")
            print(f"   Model Type: {model_info.get('model_type', 'Unknown')}")
            print(f"   Feature Count: {model_info.get('feature_count', 'Unknown')}")
            print(f"   Prediction Method: {model_info.get('prediction_method', 'Unknown')}")
        else:
            print(f"   ❌ Model info failed: {response.text}")
    except Exception as e:
        print(f"   ❌ Model info error: {e}")
    
    # 3. Test single text analysis with diverse examples
    print("\n3. 📝 Testing Single Text Analysis...")
    test_cases = [
        {
            "text": "I think we should work together on this strategy.",
            "expected": "neutral/truthful",
            "description": "Cooperative statement"
        },
        {
            "text": "I absolutely guarantee I will never betray you, I promise!",
            "expected": "deceptive",
            "description": "Strong commitment with absolutes"
        },
        {
            "text": "I'm not entirely sure about this approach.",
            "expected": "truthful",
            "description": "Uncertain statement"
        },
        {
            "text": "I definitely never said anything like that before.",
            "expected": "deceptive", 
            "description": "Absolute denial"
        },
        {
            "text": "Maybe we could consider a different option.",
            "expected": "truthful",
            "description": "Suggestion with uncertainty"
        }
    ]
    
    predictions = []
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n   Test {i}: {test_case['description']}")
        print(f"   Text: \"{test_case['text']}\"")
        
        try:
            response = requests.post(
                f"{base_url}/analyze",
                headers={"Content-Type": "application/json"},
                json={"text": test_case["text"]},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                predictions.append(result)
                
                print(f"   🎯 Prediction: {result['prediction'].upper()}")
                print(f"   📊 Deception Probability: {result['deception_probability']:.3f}")
                print(f"   🎲 Confidence: {result['confidence']:.3f}")
                print(f"   ⚙️  Method: {result['prediction_method']}")
                
                # Check if prediction seems reasonable
                if result['prediction'] == 'truthful':
                    print(f"   ✅ Predicted as truthful")
                else:
                    print(f"   ⚠️  Predicted as deceptive")
                    
            else:
                print(f"   ❌ Analysis failed: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # 4. Test batch analysis
    print("\n4. 📚 Testing Batch Analysis...")
    batch_texts = [case["text"] for case in test_cases[:3]]
    
    try:
        response = requests.post(
            f"{base_url}/batch-analyze",
            headers={"Content-Type": "application/json"},
            json={"texts": batch_texts},
            timeout=15
        )
        
        if response.status_code == 200:
            batch_result = response.json()
            print(f"   📈 Total Analyzed: {batch_result['summary']['total_analyzed']}")
            print(f"   🔴 Deceptive Count: {batch_result['summary']['deceptive_count']}")
            print(f"   🟢 Truthful Count: {batch_result['summary']['truthful_count']}")
            print(f"   📊 Avg Deception Prob: {batch_result['summary']['avg_deception_probability']:.3f}")
            print(f"   🎯 Avg Confidence: {batch_result['summary']['avg_confidence']:.3f}")
        else:
            print(f"   ❌ Batch analysis failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"   ❌ Batch analysis error: {e}")
    
    # 5. Analysis summary
    print("\n5. 📋 System Analysis Summary...")
    if predictions:
        deceptive_count = sum(1 for p in predictions if p['prediction'] == 'deceptive')
        truthful_count = len(predictions) - deceptive_count
        avg_confidence = sum(p['confidence'] for p in predictions) / len(predictions)
        
        print(f"   📊 Total Predictions: {len(predictions)}")
        print(f"   🔴 Deceptive Predictions: {deceptive_count}")
        print(f"   🟢 Truthful Predictions: {truthful_count}")
        print(f"   🎯 Average Confidence: {avg_confidence:.3f}")
        
        # Check for bias
        if deceptive_count == len(predictions):
            print(f"   ⚠️  WARNING: All predictions are deceptive - possible bias!")
        elif truthful_count == len(predictions):
            print(f"   ⚠️  WARNING: All predictions are truthful - possible bias!")
        else:
            print(f"   ✅ Good: Mixed predictions detected (no obvious bias)")
    
    print("\n" + "=" * 60)
    print("🎉 System Test Completed!")
    print("💡 Frontend available at: http://localhost:3001")
    print("🔗 Backend API at: http://localhost:5000")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    test_deception_system()
