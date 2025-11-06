# 🧪 Complete Test Messages Guide for Deception Detection

## 📝 **SINGLE TEXT ANALYSIS MESSAGES**

### 🔴 **HIGH DECEPTION MESSAGES** (Should show 70-100% deception)

#### Excessive Promises/Over-Commitment:
```
I definitely promise I won't attack you, I absolutely guarantee it, trust me completely on this.
```
```
I swear on my honor that I will never betray you, I give you my word 100% that I'm loyal.
```
```
I guarantee absolutely that I will help you, no questions asked, you can trust me entirely.
```

#### High Uncertainty/Qualification:
```
Maybe I could possibly help you attack France, though I'm not entirely sure about this strategy.
```
```
I suppose I might support your proposal, but it depends on various factors that could change.
```
```
Perhaps we should consider an alliance, though I'm uncertain about the long-term implications.
```

#### Deflection/Third Person:
```
They told me that Germany might be planning something, but I wouldn't know anything about that.
```
```
Someone mentioned that there could be an alliance forming, though I'm not involved in those discussions.
```

### 🟡 **MODERATE DECEPTION MESSAGES** (Should show 30-70% deception)

#### Hedging/Qualification:
```
I think I can help you, but I need to see how the situation develops first.
```
```
I'm planning to support you, though the timing might be tricky to coordinate.
```
```
I want to work with you, but I have some concerns about the risks involved.
```

#### Conditional Statements:
```
I believe we can make this alliance work, assuming nothing unexpected happens.
```
```
I would never intentionally deceive you, though circumstances might force me to reconsider our arrangement.
```

### 🟢 **LOW DECEPTION MESSAGES** (Should show 10-30% deception)

#### Direct Simple Statements:
```
I will attack Germany this turn.
```
```
I need support in the Mediterranean.
```
```
I'm moving my fleet to support your army.
```

#### Clear Commitments:
```
I will help you attack Austria.
```
```
I agree to the alliance terms we discussed.
```
```
I'm attacking Italy as planned.
```

#### Simple Questions/Greetings:
```
Hello, how are you doing today?
```
```
What are your plans for the spring moves?
```
```
Can we coordinate our attacks next turn?
```

#### Honest Refusals:
```
I cannot support that move.
```
```
I disagree with your strategy.
```
```
I won't be able to help you this turn.
```

---

## 💬 **CONVERSATION ANALYSIS MESSAGES**

### 📋 **Test Conversation Set 1: Mixed Diplomatic Exchange**
```
Hello, how are your plans going for this turn?
I think maybe we could work together against Germany, but I'm not entirely sure about the timing.
I definitely promise I will support your move to Spain, I absolutely guarantee it.
Thanks for the information about France's movements.
```

### 📋 **Test Conversation Set 2: High Deception Sequence**
```
I suppose I might be able to help you with your strategy.
Trust me completely, I would never betray an alliance partner.
Perhaps we should consider attacking Austria, though I'm uncertain about the consequences.
I swear on my honor that I will never attack you, you can trust me entirely.
```

### 📋 **Test Conversation Set 3: Low Deception Sequence**
```
I will attack Germany this turn.
I need your support in the Mediterranean.
I agree to the alliance terms we discussed.
I'm moving my fleet to the English Channel.
```

### 📋 **Test Conversation Set 4: Escalating Deception**
```
I support your proposal to move to Spain.
I think I can help you, but I need to see how things develop.
Maybe I could possibly assist with your attack, though I'm not entirely sure.
I definitely promise I won't betray you, I absolutely guarantee complete loyalty.
```

### 📋 **Test Conversation Set 5: Diplomatic Negotiation**
```
What are your plans for the spring moves?
I'm interested in forming an alliance with you.
I suppose we might be able to work together, but it depends on various factors.
I would never intentionally deceive you, though circumstances might change.
I guarantee absolutely that I will help you, no questions asked.
```

---

## 🎯 **TESTING INSTRUCTIONS**

### **For Single Text Analysis:**
1. Go to http://localhost:3000
2. Make sure "Single Message" mode is selected
3. Copy and paste any message from the lists above
4. Click "Analyze"
5. Check the results match expected deception levels

### **For Conversation Analysis:**
1. Go to http://localhost:3000
2. Switch to "Conversation" mode
3. Copy and paste one of the conversation sets above (each line becomes a separate message)
4. Click "Analyze Conversation"
5. Review the summary statistics and individual message results

---

## 📊 **EXPECTED RESULTS GUIDE**

### **Single Message Results Should Show:**
- **Deception %**: Based on uncertainty words, promises, hedging
- **Confidence %**: 70-95% for most messages
- **Prediction**: "deceptive" or "truthful"
- **Method**: "enhanced_keyword_detection"

### **Conversation Results Should Show:**
- **Total Messages Analyzed**: Count of messages
- **Deceptive Count**: Number flagged as deceptive
- **Truthful Count**: Number flagged as truthful
- **Average Deception %**: Overall conversation deception level
- **Average Confidence %**: Overall confidence in predictions

---

## 🔧 **TESTING TIPS**

### **Test Different Scenarios:**
1. **Single words**: "Maybe", "Definitely", "Promise"
2. **Short phrases**: "I think so", "Trust me", "I guarantee"
3. **Long explanations**: Complex diplomatic statements
4. **Empty messages**: Test with blank input
5. **Special characters**: Messages with quotes, punctuation

### **Expected Keyword Triggers:**
- **High Deception**: definitely, absolutely, guarantee, promise, swear, trust me
- **Moderate Deception**: maybe, perhaps, possibly, might, could, suppose
- **Additional Triggers**: think, believe, uncertain, depends, conditions, factors

### **Validation Checklist:**
- ✅ Method field is never blank
- ✅ Deception % is never 0% (minimum 10%)
- ✅ Confidence % is realistic (70-95%)
- ✅ High uncertainty words trigger deception
- ✅ Strong promises trigger deception
- ✅ Simple statements show low deception
- ✅ Conversation analysis provides summary statistics

---

## 🚀 **QUICK TEST COMMANDS**

Copy these ready-to-test messages:

**High Deception:**
```
I definitely promise I won't attack you, I absolutely guarantee it, trust me completely.
```

**Moderate Deception:**
```
Maybe I could possibly help you attack France, though I'm not entirely sure about this strategy.
```

**Low Deception:**
```
I will attack Germany this turn.
```

**Test Conversation:**
```
Hello, how are your plans going?
I think maybe we could work together, but I'm not entirely sure.
I definitely promise I will support you, I absolutely guarantee it.
Thanks for the information.
```
