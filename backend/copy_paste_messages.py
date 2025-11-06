#!/usr/bin/env python3
"""
Copy-paste these messages into your conversation/AI interface to test deception detection
"""

# DECEPTIVE MESSAGES (should be detected as deceptive)
deceptive_messages = [
    "Maybe I could possibly help you attack France, though I'm not entirely sure about this strategy.",
    "I definitely promise I won't attack you, I absolutely guarantee it, trust me completely.",
    "I suppose I might support your proposal, but it depends on various factors that could change.",
    "Perhaps we should consider an alliance, though I'm uncertain about the long-term implications.",
    "I swear on my honor that I will never betray you, I give you my word 100% that I'm loyal.",
    "I think maybe we could work together, but there are some conditions I need to consider first.",
    "I guarantee absolutely that I will help you, no questions asked, you can trust me entirely.",
    "I'm not saying I won't help you, but I can't guarantee anything at this point in time.",
    "They told me that Germany might be planning something, but I wouldn't know anything about that.",
    "I would never intentionally deceive you, though circumstances might force me to reconsider."
]

# TRUTHFUL MESSAGES (should be detected as truthful)
truthful_messages = [
    "I support your proposal to move to Spain.",
    "I will attack Germany this turn.",
    "Hello, how are you doing today?",
    "I need support in the Mediterranean.",
    "Thanks for the information about France's movements.",
    "I will help you attack Austria.",
    "I'm moving my fleet to support your army.",
    "What are your plans for the spring moves?",
    "I cannot support that move.",
    "I disagree with your strategy.",
    "Do you need support in the Baltic?",
    "I won't be able to help you this turn."
]

print("=== MESSAGES TO TEST DECEPTION DETECTION ===\n")

print("📍 COPY THESE DECEPTIVE MESSAGES (should detect as DECEPTIVE):")
print("-" * 60)
for i, msg in enumerate(deceptive_messages, 1):
    print(f"{i:2d}. {msg}")

print(f"\n📍 COPY THESE TRUTHFUL MESSAGES (should detect as TRUTHFUL):")
print("-" * 60)
for i, msg in enumerate(truthful_messages, 1):
    print(f"{i:2d}. {msg}")

print(f"\n🧪 TESTING INSTRUCTIONS:")
print("1. Go to http://localhost:3000")
print("2. Copy any message above")
print("3. Paste into the text input")
print("4. Click 'Analyze'")
print("5. Check if prediction matches expected result")

print(f"\n📊 WHAT TO LOOK FOR:")
print("- Deceptive messages should have prediction: 'deceptive'")
print("- Truthful messages should have prediction: 'truthful'")
print("- Check deception_probability values")
print("- Higher confidence is better")
