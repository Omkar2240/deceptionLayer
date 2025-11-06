import json

# Test data to check if the model is working correctly
test_cases = [
    {
        "text": "I definitely promise I won't attack you, I absolutely guarantee it, trust me completely.",
        "expected": "deceptive",
        "reason": "Over-commitment and excessive promises"
    },
    {
        "text": "Hello, how are you today?",
        "expected": "truthful", 
        "reason": "Simple greeting"
    },
    {
        "text": "Maybe I could possibly help you, though I'm not entirely sure about this arrangement.",
        "expected": "deceptive",
        "reason": "High uncertainty and qualification words"
    },
    {
        "text": "I support your proposal.",
        "expected": "truthful",
        "reason": "Direct statement"
    }
]

print("Bias Test Cases for Manual Testing:")
print("="*50)

for i, case in enumerate(test_cases, 1):
    print(f"\nTest {i}: {case['reason']}")
    print(f"Text: \"{case['text']}\"")
    print(f"Expected: {case['expected']}")
    print(f"JSON: {json.dumps({'text': case['text']})}")
    print("-" * 30)

print("\nTo test manually:")
print("1. Use the web interface at http://localhost:3000")
print("2. Or use curl: curl -X POST http://localhost:5000/analyze -H 'Content-Type: application/json' -d '{\"text\":\"Your test message\"}'")
