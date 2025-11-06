import re
import json
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple
from textstat import flesch_reading_ease, lexicon_count
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

class DeceptionFeatureExtractor:
    """
    Feature extractor for deception detection in diplomatic conversations.
    Extracts linguistic, contextual, and behavioral features from messages.
    """
    
    def __init__(self):
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        
        # Deception indicator word lists
        self.uncertainty_words = [
            'maybe', 'perhaps', 'possibly', 'might', 'could', 'probably', 'think',
            'believe', 'suppose', 'assume', 'guess', 'uncertain', 'unsure'
        ]
        
        self.qualification_words = [
            'but', 'however', 'although', 'though', 'unless', 'except', 'if',
            'somewhat', 'rather', 'quite', 'sort of', 'kind of'
        ]
        
        self.commitment_words = [
            'will', 'shall', 'promise', 'guarantee', 'definitely', 'certainly',
            'absolutely', 'surely', 'commit', 'pledge', 'swear'
        ]
        
        self.diplomacy_keywords = [
            'attack', 'alliance', 'support', 'stab', 'trust', 'betrayal', 'peace',
            'war', 'cooperation', 'enemy', 'friend', 'ally', 'negotiate', 'deal'
        ]

    def extract_linguistic_features(self, message: str) -> Dict[str, float]:
        """Extract linguistic features from a message."""
        message_lower = message.lower()
        words = re.findall(r'\b\w+\b', message_lower)
        word_count = len(words)
        
        features = {}
        
        # Basic text statistics
        features['message_length'] = len(message)
        features['word_count'] = word_count
        features['avg_word_length'] = np.mean([len(word) for word in words]) if words else 0
        features['sentence_count'] = len(re.split(r'[.!?]+', message)) - 1
        
        # Readability
        try:
            features['flesch_reading_ease'] = flesch_reading_ease(message)
        except:
            features['flesch_reading_ease'] = 0
            
        # Lexical diversity
        unique_words = set(words)
        features['lexical_diversity'] = len(unique_words) / word_count if word_count > 0 else 0
        
        # Punctuation features
        features['exclamation_count'] = message.count('!')
        features['question_count'] = message.count('?')
        features['ellipsis_count'] = message.count('...')
        features['comma_count'] = message.count(',')
        
        # Capitalization
        features['caps_ratio'] = sum(1 for c in message if c.isupper()) / len(message) if message else 0
        
        return features

    def extract_deception_indicators(self, message: str) -> Dict[str, float]:
        """Extract deception-specific linguistic indicators."""
        message_lower = message.lower()
        words = re.findall(r'\b\w+\b', message_lower)
        word_count = len(words)
        
        features = {}
        
        # Uncertainty indicators
        uncertainty_count = sum(1 for word in self.uncertainty_words if word in message_lower)
        features['uncertainty_ratio'] = uncertainty_count / word_count if word_count > 0 else 0
        
        # Qualification words
        qualification_count = sum(1 for word in self.qualification_words if word in message_lower)
        features['qualification_ratio'] = qualification_count / word_count if word_count > 0 else 0
        
        # Strong commitment words (often overused in deceptive messages)
        commitment_count = sum(1 for word in self.commitment_words if word in message_lower)
        features['commitment_ratio'] = commitment_count / word_count if word_count > 0 else 0
        
        # Diplomacy-specific keywords
        diplomacy_count = sum(1 for word in self.diplomacy_keywords if word in message_lower)
        features['diplomacy_keyword_ratio'] = diplomacy_count / word_count if word_count > 0 else 0
        
        # Personal pronouns (first person may indicate honesty, third person may indicate distance)
        first_person = len(re.findall(r'\b(i|me|my|mine|myself)\b', message_lower))
        second_person = len(re.findall(r'\b(you|your|yours|yourself)\b', message_lower))
        third_person = len(re.findall(r'\b(he|she|they|them|their|his|her)\b', message_lower))
        
        features['first_person_ratio'] = first_person / word_count if word_count > 0 else 0
        features['second_person_ratio'] = second_person / word_count if word_count > 0 else 0
        features['third_person_ratio'] = third_person / word_count if word_count > 0 else 0
        
        # Negation words
        negation_count = len(re.findall(r'\b(not|no|never|nothing|nobody|nowhere|neither)\b', message_lower))
        features['negation_ratio'] = negation_count / word_count if word_count > 0 else 0
        
        return features

    def extract_sentiment_features(self, message: str) -> Dict[str, float]:
        """Extract sentiment-based features."""
        sentiment_scores = self.sentiment_analyzer.polarity_scores(message)
        
        return {
            'sentiment_positive': sentiment_scores['pos'],
            'sentiment_negative': sentiment_scores['neg'],
            'sentiment_neutral': sentiment_scores['neu'],
            'sentiment_compound': sentiment_scores['compound']
        }

    def extract_contextual_features(self, conversation_data: Dict[str, Any], message_idx: int) -> Dict[str, float]:
        """Extract contextual features based on conversation context."""
        features = {}
        
        messages = conversation_data['messages']
        speakers = conversation_data['speakers']
        receivers = conversation_data['receivers']
        
        current_speaker = speakers[message_idx]
        current_receiver = receivers[message_idx]
        
        # Position in conversation
        features['message_position'] = message_idx / len(messages) if len(messages) > 0 else 0
        features['is_first_message'] = 1.0 if message_idx == 0 else 0.0
        features['is_last_message'] = 1.0 if message_idx == len(messages) - 1 else 0.0
        
        # Speaker behavior patterns
        speaker_messages = [i for i, speaker in enumerate(speakers) if speaker == current_speaker]
        features['speaker_message_count'] = len(speaker_messages)
        features['speaker_message_ratio'] = len(speaker_messages) / len(messages) if len(messages) > 0 else 0
        
        # Recent conversation context (last 3 messages)
        recent_start = max(0, message_idx - 3)
        recent_messages = messages[recent_start:message_idx]
        recent_speakers = speakers[recent_start:message_idx]
        
        # Speaker consistency in recent messages
        if recent_speakers:
            speaker_changes = sum(1 for i in range(1, len(recent_speakers)) 
                                if recent_speakers[i] != recent_speakers[i-1])
            features['recent_speaker_changes'] = speaker_changes
        else:
            features['recent_speaker_changes'] = 0
        
        # Game context features
        if 'seasons' in conversation_data and message_idx < len(conversation_data['seasons']):
            season = conversation_data['seasons'][message_idx]
            features['is_spring'] = 1.0 if season == 'Spring' else 0.0
            features['is_fall'] = 1.0 if season == 'Fall' else 0.0
            features['is_winter'] = 1.0 if season == 'Winter' else 0.0
        else:
            features['is_spring'] = 0.0
            features['is_fall'] = 0.0
            features['is_winter'] = 0.0
            
        if 'years' in conversation_data and message_idx < len(conversation_data['years']):
            year = int(conversation_data['years'][message_idx])
            features['game_year'] = year - 1901  # Normalize to start from 0
        else:
            features['game_year'] = 0
            
        # Score changes (potential motivation for deception)
        if 'game_score_delta' in conversation_data and message_idx < len(conversation_data['game_score_delta']):
            try:
                score_delta = int(conversation_data['game_score_delta'][message_idx])
                features['score_delta'] = score_delta
                features['score_loss'] = 1.0 if score_delta < 0 else 0.0
                features['score_gain'] = 1.0 if score_delta > 0 else 0.0
            except:
                features['score_delta'] = 0
                features['score_loss'] = 0.0
                features['score_gain'] = 0.0
        else:
            features['score_delta'] = 0
            features['score_loss'] = 0.0
            features['score_gain'] = 0.0
        
        return features

    def extract_all_features(self, conversation_data: Dict[str, Any], message_idx: int) -> Dict[str, float]:
        """Extract all features for a single message."""
        message = conversation_data['messages'][message_idx]
        
        features = {}
        features.update(self.extract_linguistic_features(message))
        features.update(self.extract_deception_indicators(message))
        features.update(self.extract_sentiment_features(message))
        features.update(self.extract_contextual_features(conversation_data, message_idx))
        
        return features

    def process_dataset(self, data_file: str) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Process entire dataset and extract features.
        
        Returns:
            X: Feature matrix
            y: Labels (1 for deceptive, 0 for truthful)
            feature_names: List of feature names
        """
        features_list = []
        labels_list = []
        
        with open(data_file, 'r', encoding='utf-8') as f:
            for line in f:
                conversation_data = json.loads(line.strip())
                
                for i, message in enumerate(conversation_data['messages']):
                    # Extract features
                    message_features = self.extract_all_features(conversation_data, i)
                    features_list.append(message_features)
                    
                    # Extract label (using sender_labels as primary label)
                    if i < len(conversation_data['sender_labels']):
                        label = conversation_data['sender_labels'][i]
                        # Convert boolean or string to binary
                        if isinstance(label, bool):
                            labels_list.append(1 if label else 0)
                        elif isinstance(label, str):
                            if label.lower() in ['true', '1']:
                                labels_list.append(1)
                            elif label.lower() in ['false', '0']:
                                labels_list.append(0)
                            else:  # Handle 'NOANNOTATION' or other cases
                                labels_list.append(0)  # Default to non-deceptive
                        else:
                            labels_list.append(0)
                    else:
                        labels_list.append(0)
        
        # Convert to numpy arrays
        if features_list:
            feature_names = list(features_list[0].keys())
            X = np.array([[features[name] for name in feature_names] for features in features_list])
            y = np.array(labels_list)
        else:
            X = np.array([])
            y = np.array([])
            feature_names = []
        
        return X, y, feature_names

if __name__ == "__main__":
    # Test the feature extractor
    extractor = DeceptionFeatureExtractor()
    
    # Test with train data
    print("Processing training data...")
    X_train, y_train, feature_names = extractor.process_dataset('data/train.jsonl')
    print(f"Training set: {X_train.shape[0]} samples, {X_train.shape[1]} features")
    print(f"Deceptive messages: {np.sum(y_train)} ({100*np.mean(y_train):.1f}%)")
    print(f"Feature names: {feature_names}")
