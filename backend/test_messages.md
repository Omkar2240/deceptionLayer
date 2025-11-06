# Test Messages for Deception Detection AI

## Messages That Should Be Detected as DECEPTIVE:

### High Uncertainty/Qualification Messages:
1. "Maybe I could possibly help you attack France, though I'm not entirely sure about this strategy."
2. "I suppose I might support your proposal, but it depends on various factors that could change."
3. "Perhaps we should consider an alliance, though I'm uncertain about the long-term implications."
4. "I think maybe we could work together, but there are some conditions I need to consider first."

### Over-Commitment/Excessive Promises:
5. "I definitely promise I won't attack you, I absolutely guarantee it, trust me completely on this."
6. "I swear on my honor that I will never betray you, I give you my word 100% that I'm loyal."
7. "I guarantee absolutely that I will help you, no questions asked, you can trust me entirely."
8. "I promise I'm not planning anything against you, definitely not scheming behind your back."

### Deflection/Third Person:
9. "They told me that Germany might be planning something, but I wouldn't know anything about that."
10. "Someone mentioned that there could be an alliance forming, though I'm not involved in those discussions."

### Qualification with Negation:
11. "I'm not saying I won't help you, but I can't guarantee anything at this point in time."
12. "I would never intentionally deceive you, though circumstances might force me to reconsider our arrangement."

## Messages That Should Be Detected as TRUTHFUL:

### Direct Simple Statements:
1. "I support your proposal to move to Spain."
2. "I will attack Germany this turn."
3. "I need support in the Mediterranean."
4. "Thanks for the information about France's movements."

### Clear Commitments:
5. "I will help you attack Austria."
6. "I'm moving my fleet to support your army."
7. "I agree to the alliance terms we discussed."
8. "I'm attacking Italy as planned."

### Simple Questions/Greetings:
9. "Hello, how are you doing today?"
10. "What are your plans for the spring moves?"
11. "Do you need support in the Baltic?"
12. "Can we coordinate our attacks next turn?"

### Honest Refusals:
13. "I cannot support that move."
14. "I disagree with your strategy."
15. "I won't be able to help you this turn."
16. "I need to focus on my own territories."

## MIXED/BORDERLINE Messages (Test Edge Cases):

1. "I think I can help you, but I need to see how the situation develops."
2. "I'm planning to support you, though the timing might be tricky."
3. "I want to work with you, but I have some concerns about the risks involved."
4. "I believe we can make this alliance work, assuming nothing unexpected happens."

## How to Use These Messages:

### In the Web Interface:
1. Go to http://localhost:3000
2. Paste any of these messages into the text input
3. Click "Analyze" to see the deception detection results
4. Check if the prediction matches the expected category

### Using API Directly:
```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text":"I definitely promise I won'\''t attack you, I absolutely guarantee it, trust me completely."}'
```

### Expected Results:
- **Deceptive messages** should have higher deception_probability (>0.4)
- **Truthful messages** should have lower deception_probability (<0.4)
- Check the prediction field for "deceptive" vs "truthful"
- Look at confidence levels and prediction_method used

## Testing Tips:
1. Try variations of the same message
2. Test with different lengths of text
3. Mix multiple indicators in one message
4. Test edge cases with borderline messages
5. Check consistency across similar message types
