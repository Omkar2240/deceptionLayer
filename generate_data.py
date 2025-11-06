!/usr/bin/env python3
"""
Simple script to generate synthetic data and train the model
"""

import os
import sys
import json
import random

# Add backend to path
sys.path.append('backend')

def create_simple_dataset():
    """Create a simple balanced dataset"""
    
    # Simple truthful examples
    truthful_examples = [
        "I went to the store yesterday.",
        "I studied for about two hours.",
        "I'm not sure about the answer.",
        "I made a mistake on the test.",
        "I forgot to call my friend.",
        "I was tired after work.",
        "I don't remember exactly when.",
        "I think it was around 3 PM.",
        "I couldn't finish the project.",
        "I need help with this task.",
        "I was late to the meeting.",
        "I didn't understand the question.",
        "I lost my keys somewhere.",
        "I fell asleep during the movie.",
        "I ordered pizza for dinner.",
        "I walked to work today.",
        "I called my mom yesterday.",
        "I read a book last night.",
        "I watched TV after dinner.",
        "I cleaned my room this morning."
    ]
    
    # Simple deceptive examples
    deceptive_examples = [
        "I definitely never touched your phone.",
        "I was absolutely studying the entire time.",
        "I always tell the complete truth.",
        "I never make any mistakes ever.",
        "I was certainly at home all evening.",
        "I completely understand everything perfectly.",
        "I absolutely finished all my homework.",
        "I was definitely paying attention the whole time.",
        "I never eat junk food at all.",
        "I always exercise exactly 30 minutes daily.",
        "I was totally focused during the entire meeting.",
        "I never use my phone during class.",
        "I definitely sent all the emails correctly.",
        "I was absolutely honest about everything.",
        "I never procrastinate on any assignments.",
        "I always arrive exactly on time.",
        "I completely finished the project perfectly.",
        "I was definitely not involved in anything.",
        "I absolutely never take shortcuts.",
        "I was certainly not distracted at all."
    ]
    
    # Create conversation format
    conversations = []
    
    # Create multiple conversations
    for conv_id in range(100):
        # Randomly select messages for this conversation
        num_messages = random.randint(3, 6)
        messages = []
        sender_labels = []
        receiver_labels = []
        
        for _ in range(num_messages):
            if random.random() < 0.5:  # 50% truthful
                message = random.choice(truthful_examples)
                sender_labels.append(True)  # True = truthful
                receiver_labels.append(True)
            else:  # 50% deceptive
                message = random.choice(deceptive_examples)
                sender_labels.append(False)  # False = deceptive
                receiver_labels.append(False)
            
            messages.append(message)
        
        conversation = {
            'messages': messages,
            'sender_labels': sender_labels,
            'receiver_labels': receiver_labels,
            'speakers': ['person_a', 'person_b'] * (num_messages // 2 + 1),
            'receivers': ['person_b', 'person_a'] * (num_messages // 2 + 1),
            'absolute_message_index': list(range(num_messages)),
            'relative_message_index': list(range(num_messages)),
            'seasons': ['Spring'] * num_messages,
            'years': ['2024'] * num_messages,
            'game_score': [str(random.randint(1, 10)) for _ in range(num_messages)],
            'game_score_delta': ['0'] * num_messages,
            'players': ['person_a', 'person_b'],
            'game_id': conv_id
        }
        
        conversations.append(conversation)
    
    return conversations

def save_jsonl(data, filename):
    """Save data to JSONL format"""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        for item in data:
            f.write(json.dumps(item) + '\n')

def main():
    """Generate dataset and save"""
    print("Generating simple balanced dataset...")
    
    conversations = create_simple_dataset()
    
    # Split into train/val/test
    random.shuffle(conversations)
    
    train_size = int(0.7 * len(conversations))
    val_size = int(0.15 * len(conversations))
    
    train_data = conversations[:train_size]
    val_data = conversations[train_size:train_size + val_size]
    test_data = conversations[train_size + val_size:]
    
    # Save datasets
    save_jsonl(train_data, 'data/train.jsonl')
    save_jsonl(val_data, 'data/validation.jsonl')
    save_jsonl(test_data, 'data/test.jsonl')
    
    print(f"Generated {len(train_data)} training conversations")
    print(f"Generated {len(val_data)} validation conversations")
    print(f"Generated {len(test_data)} test conversations")
    
    # Count labels for balance check
    total_truthful = 0
    total_deceptive = 0
    
    for conv in conversations:
        for label in conv['sender_labels']:
            if label:
                total_truthful += 1
            else:
                total_deceptive += 1
    
    print(f"\nDataset Balance:")
    print(f"Truthful messages: {total_truthful}")
    print(f"Deceptive messages: {total_deceptive}")
    print(f"Balance ratio: {total_truthful/total_deceptive:.2f}")
    print("Dataset generation completed!")

if __name__ == "__main__":
    main()
