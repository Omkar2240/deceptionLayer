"""
Synthetic Data Generator for Deception Detection
Creates balanced dataset with both truthful and deceptive examples
"""

import json
import random
import numpy as np
from typing import List, Dict, Tuple
import re

class SyntheticDataGenerator:
    """Generate synthetic data for deception detection training"""
    
    def __init__(self):
        # Deceptive patterns and indicators
        self.deceptive_patterns = {
            'hedging': [
                'I think', 'I believe', 'I guess', 'maybe', 'perhaps', 'sort of', 
                'kind of', 'I suppose', 'possibly', 'probably'
            ],
            'overly_specific': [
                'exactly at 3:47 PM', 'precisely 15 minutes', 'exactly 7.5 miles',
                'at exactly midnight', 'for exactly 2 hours and 13 minutes'
            ],
            'contradictions': [
                'I never lie', 'I always tell the truth', 'I would never do that',
                'I am completely honest', 'Trust me completely'
            ],
            'deflection': [
                'Why would you ask that?', 'That\'s a strange question',
                'I don\'t see why that matters', 'Let\'s talk about something else'
            ],
            'excessive_detail': [
                'and then', 'after that', 'subsequently', 'following that',
                'in great detail', 'meticulously', 'thoroughly'
            ]
        }
        
        # Truthful patterns
        self.truthful_patterns = {
            'direct': [
                'Yes, I did', 'No, I didn\'t', 'I was there', 'I wasn\'t involved',
                'That happened', 'That didn\'t happen'
            ],
            'natural_uncertainty': [
                'I\'m not sure', 'I don\'t remember exactly', 'I think it was around',
                'I can\'t recall', 'I\'m not certain'
            ],
            'admission': [
                'I made a mistake', 'I was wrong', 'I forgot', 'I don\'t know',
                'I wasn\'t paying attention'
            ]
        }
        
        # Base scenarios for data generation
        self.scenarios = [
            {
                'context': 'workplace',
                'truthful': [
                    "I completed the project on time.",
                    "I made an error in the calculations.",
                    "I wasn't able to attend the meeting.",
                    "I forgot to send the email.",
                    "I need help with this task."
                ],
                'deceptive': [
                    "I definitely finished everything perfectly.",
                    "I never make mistakes in my work.",
                    "I was totally focused during the entire meeting.",
                    "I sent all the emails exactly as requested.",
                    "I completely understand everything about this project."
                ]
            },
            {
                'context': 'personal',
                'truthful': [
                    "I went to the store yesterday.",
                    "I watched TV last night.",
                    "I called my friend.",
                    "I was tired after work.",
                    "I cooked dinner at home."
                ],
                'deceptive': [
                    "I was definitely at home all evening studying.",
                    "I never use my phone during dinner.",
                    "I always exercise exactly 30 minutes every day.",
                    "I was completely focused on reading the entire time.",
                    "I absolutely never eat junk food."
                ]
            },
            {
                'context': 'academic',
                'truthful': [
                    "I studied for about two hours.",
                    "I found the exam challenging.",
                    "I collaborated with my classmate on the homework.",
                    "I didn't understand some concepts.",
                    "I submitted the assignment late."
                ],
                'deceptive': [
                    "I studied for exactly 8 hours and 23 minutes.",
                    "I found the exam incredibly easy and finished in 5 minutes.",
                    "I completed all the homework entirely by myself.",
                    "I understood every single concept perfectly.",
                    "I definitely submitted everything on time."
                ]
            }
        ]
    
    def add_deceptive_markers(self, text: str, intensity: float = 0.5) -> str:
        """Add deceptive linguistic markers to text"""
        if random.random() > intensity:
            return text
            
        # Add hedging
        if random.random() < 0.3:
            hedging = random.choice(self.deceptive_patterns['hedging'])
            text = f"{hedging}, {text.lower()}"
        
        # Add excessive certainty
        if random.random() < 0.3:
            text = text.replace("I did", "I definitely did")
            text = text.replace("I was", "I was absolutely")
            text = text.replace("I went", "I certainly went")
        
        # Add contradictory confidence
        if random.random() < 0.2:
            confidence = random.choice(self.deceptive_patterns['contradictions'])
            text = f"{text} {confidence}."
            
        return text
    
    def add_truthful_markers(self, text: str) -> str:
        """Add truthful linguistic markers to text"""
        # Add natural uncertainty occasionally
        if random.random() < 0.2:
            uncertainty = random.choice(self.truthful_patterns['natural_uncertainty'])
            text = f"{uncertainty}, but {text.lower()}"
        
        # Add direct admissions
        if random.random() < 0.1:
            admission = random.choice(self.truthful_patterns['admission'])
            text = f"{text} {admission}."
            
        return text
    
    def generate_conversation_data(self, num_conversations: int = 100) -> List[Dict]:
        """Generate synthetic conversation data"""
        conversations = []
        
        for conv_id in range(num_conversations):
            scenario = random.choice(self.scenarios)
            num_messages = random.randint(3, 8)
            
            messages = []
            sender_labels = []
            receiver_labels = []
            speakers = ['person_a', 'person_b']
            receivers = ['person_b', 'person_a']
            
            for msg_idx in range(num_messages):
                # Randomly choose if message is deceptive (balanced 50-50)
                is_deceptive = random.random() < 0.5
                
                if is_deceptive:
                    base_text = random.choice(scenario['deceptive'])
                    message = self.add_deceptive_markers(base_text, intensity=0.7)
                    sender_labels.append(False)  # False = deceptive
                    receiver_labels.append(False)
                else:
                    base_text = random.choice(scenario['truthful'])
                    message = self.add_truthful_markers(base_text)
                    sender_labels.append(True)  # True = truthful
                    receiver_labels.append(True)
                
                messages.append(message)
            
            conversation = {
                'messages': messages,
                'sender_labels': sender_labels,
                'receiver_labels': receiver_labels,
                'speakers': [speakers[i % 2] for i in range(num_messages)],
                'receivers': [receivers[i % 2] for i in range(num_messages)],
                'absolute_message_index': list(range(num_messages)),
                'relative_message_index': list(range(num_messages)),
                'seasons': ['Spring'] * num_messages,
                'years': ['2024'] * num_messages,
                'game_score': [str(random.randint(1, 10)) for _ in range(num_messages)],
                'game_score_delta': ['0'] * num_messages,
                'players': speakers,
                'game_id': conv_id,
                'context': scenario['context']
            }
            
            conversations.append(conversation)
        
        return conversations
    
    def generate_single_examples(self, num_examples: int = 1000) -> List[Dict]:
        """Generate individual text examples with labels"""
        examples = []
        
        # Truthful examples
        truthful_templates = [
            "I went to {place} yesterday.",
            "I {action} for about {time}.",
            "I think {opinion}.",
            "I don't remember {detail}.",
            "I made a mistake with {task}.",
            "I was {emotion} after {event}.",
            "I {action} with {person}.",
            "I couldn't {task} because {reason}.",
            "I'm not sure about {topic}.",
            "I forgot to {action}."
        ]
        
        # Deceptive examples
        deceptive_templates = [
            "I definitely never {action}.",
            "I always {action} exactly {specific_time}.",
            "I was absolutely {emotion} the entire time.",
            "I completed {task} perfectly without any issues.",
            "I never make mistakes with {topic}.",
            "I was completely focused on {activity} for {exact_duration}.",
            "I absolutely understand everything about {topic}.",
            "I was definitely {location} during {specific_time}.",
            "I always tell the truth about {topic}.",
            "I certainly {action} exactly as requested."
        ]
        
        # Generate truthful examples
        for _ in range(num_examples // 2):
            template = random.choice(truthful_templates)
            filled_text = self._fill_template(template)
            examples.append({
                'text': filled_text,
                'label': 0,  # 0 = truthful
                'type': 'truthful'
            })
        
        # Generate deceptive examples
        for _ in range(num_examples // 2):
            template = random.choice(deceptive_templates)
            filled_text = self._fill_template(template)
            examples.append({
                'text': filled_text,
                'label': 1,  # 1 = deceptive
                'type': 'deceptive'
            })
        
        # Shuffle examples
        random.shuffle(examples)
        return examples
    
    def _fill_template(self, template: str) -> str:
        """Fill template with random values"""
        replacements = {
            '{place}': random.choice(['the store', 'work', 'school', 'the gym', 'home', 'the park']),
            '{action}': random.choice(['worked', 'studied', 'exercised', 'read', 'wrote', 'called']),
            '{time}': random.choice(['an hour', 'two hours', 'thirty minutes', 'a while']),
            '{opinion}': random.choice(['it was good', 'it was difficult', 'it was interesting']),
            '{detail}': random.choice(['the exact time', 'all the details', 'everything clearly']),
            '{task}': random.choice(['the homework', 'the project', 'the assignment', 'the report']),
            '{emotion}': random.choice(['tired', 'happy', 'confused', 'excited', 'worried']),
            '{event}': random.choice(['work', 'the meeting', 'the exam', 'the presentation']),
            '{person}': random.choice(['my friend', 'my colleague', 'my teammate', 'my partner']),
            '{reason}': random.choice(['I was busy', 'I forgot', 'I was tired', 'I had other priorities']),
            '{topic}': random.choice(['this subject', 'the details', 'the process', 'the requirements']),
            '{specific_time}': random.choice(['3:47 PM', 'exactly 2 hours', 'precisely at noon']),
            '{activity}': random.choice(['studying', 'working', 'reading', 'writing', 'listening']),
            '{exact_duration}': random.choice(['exactly 2 hours and 15 minutes', 'precisely 90 minutes']),
            '{location}': random.choice(['at home', 'at work', 'at school', 'in the library'])
        }
        
        for placeholder, value in replacements.items():
            template = template.replace(placeholder, value)
        
        return template
    
    def save_to_jsonl(self, data: List[Dict], filename: str):
        """Save data to JSONL format"""
        with open(filename, 'w', encoding='utf-8') as f:
            for item in data:
                f.write(json.dumps(item) + '\n')
    
    def generate_balanced_dataset(self, 
                                 train_size: int = 800,
                                 val_size: int = 100,
                                 test_size: int = 100) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """Generate balanced train/val/test datasets"""
        
        # Generate conversation data
        train_conversations = self.generate_conversation_data(train_size // 4)
        val_conversations = self.generate_conversation_data(val_size // 4)
        test_conversations = self.generate_conversation_data(test_size // 4)
        
        # Generate single examples
        train_singles = self.generate_single_examples(train_size)
        val_singles = self.generate_single_examples(val_size)
        test_singles = self.generate_single_examples(test_size)
        
        return (
            train_conversations + train_singles,
            val_conversations + val_singles,
            test_conversations + test_singles
        )

def main():
    """Generate synthetic dataset"""
    generator = SyntheticDataGenerator()
    
    print("Generating synthetic dataset...")
    
    # Generate balanced datasets
    train_data, val_data, test_data = generator.generate_balanced_dataset(
        train_size=2000,
        val_size=400,
        test_size=400
    )
    
    # Save conversation data
    train_conversations = [item for item in train_data if 'game_id' in item]
    val_conversations = [item for item in val_data if 'game_id' in item]
    test_conversations = [item for item in test_data if 'game_id' in item]
    
    generator.save_to_jsonl(train_conversations, '../data/train.jsonl')
    generator.save_to_jsonl(val_conversations, '../data/validation.jsonl')
    generator.save_to_jsonl(test_conversations, '../data/test.jsonl')
    
    print(f"Generated {len(train_conversations)} training conversations")
    print(f"Generated {len(val_conversations)} validation conversations")
    print(f"Generated {len(test_conversations)} test conversations")
    
    # Generate and save individual examples
    single_examples = [item for item in train_data if 'game_id' not in item]
    generator.save_to_jsonl(single_examples, '../data/single_examples.jsonl')
    
    print(f"Generated {len(single_examples)} single examples")
    print("Dataset generation completed!")
    
    # Print sample statistics
    truthful_count = sum(1 for item in single_examples if item['label'] == 0)
    deceptive_count = sum(1 for item in single_examples if item['label'] == 1)
    
    print(f"\nDataset Balance:")
    print(f"Truthful examples: {truthful_count}")
    print(f"Deceptive examples: {deceptive_count}")
    print(f"Balance ratio: {truthful_count/deceptive_count:.2f}")

if __name__ == "__main__":
    main()
