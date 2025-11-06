#!/usr/bin/env python3
"""
Retrain the deception detection model with bias correction and balanced data.
This script addresses the issue where the model only predicts "truthful".
"""

import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVM
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.utils import resample
from feature_extractor import DeceptionFeatureExtractor
import joblib
import os

def load_jsonl_data(file_path):
    """Load data from JSONL file."""
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    data.append(json.loads(line))
    except FileNotFoundError:
        print(f"File {file_path} not found.")
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
    return data

def extract_features_from_conversations(conversations, feature_extractor):
    """Extract features from conversation data."""
    features_list = []
    labels = []
    
    for conversation in conversations:
        messages = conversation.get('messages', [])
        sender_labels = conversation.get('sender_labels', [])
        
        # Create conversation data structure
        conv_data = {
            'messages': messages,
            'speakers': conversation.get('speakers', ['player'] * len(messages)),
            'receivers': conversation.get('receivers', ['other'] * len(messages)),
            'sender_labels': sender_labels,
            'receiver_labels': conversation.get('receiver_labels', [False] * len(messages)),
            'seasons': conversation.get('seasons', ['Spring'] * len(messages)),
            'years': conversation.get('years', ['1901'] * len(messages)),
            'game_score': conversation.get('game_score', ['3'] * len(messages)),
            'game_score_delta': conversation.get('game_score_delta', ['0'] * len(messages)),
            'absolute_message_index': list(range(len(messages))),
            'relative_message_index': list(range(len(messages)))
        }
        
        # Extract features for each message
        for i, message in enumerate(messages):
            if i < len(sender_labels):
                features = feature_extractor.extract_all_features(conv_data, i)
                features_list.append(features)
                labels.append(1 if sender_labels[i] else 0)  # 1 = deceptive, 0 = truthful
    
    return features_list, labels

def create_synthetic_deceptive_examples(feature_extractor, num_examples=50):
    """Create synthetic examples that are clearly deceptive to balance training data."""
    synthetic_features = []
    synthetic_labels = []
    
    # Examples with clear deception indicators
    deceptive_examples = [
        "I definitely won't attack you, I promise absolutely that I'm your ally forever",
        "Maybe we could possibly work together, though I'm not entirely sure about this arrangement",
        "I suppose I might support you, but it depends on various factors that could change",
        "Trust me completely, I would never ever betray you, I swear on my honor",
        "Perhaps we should consider an alliance, though I'm uncertain about the long-term implications",
        "I guarantee 100% that I will help you, no questions asked, absolutely certain",
        "Well, I think maybe we could work together, but there are some conditions to consider",
        "I promise I'm not planning anything against you, definitely not scheming behind your back",
        "Maybe I could help you attack France, though I'm not completely sure about this strategy",
        "I absolutely will not support Germany, I give you my word that I'll never help them"
    ]
    
    # Create variations and extract features
    for base_example in deceptive_examples:
        for variation in range(num_examples // len(deceptive_examples) + 1):
            # Add some variation to the examples
            if variation == 0:
                text = base_example
            else:
                # Simple variations
                variations = [
                    base_example.replace("definitely", "certainly"),
                    base_example.replace("maybe", "perhaps"),
                    base_example.replace("I promise", "I guarantee"),
                    base_example + " Trust me on this.",
                    "Honestly, " + base_example.lower(),
                ]
                text = variations[variation % len(variations)]
            
            # Create mock conversation data
            mock_conversation = {
                'messages': [text],
                'speakers': ['player'],
                'receivers': ['other'],
                'sender_labels': [True],
                'receiver_labels': [False],
                'seasons': ['Spring'],
                'years': ['1901'],
                'game_score': ['3'],
                'game_score_delta': ['0'],
                'absolute_message_index': [0],
                'relative_message_index': [0]
            }
            
            features = feature_extractor.extract_all_features(mock_conversation, 0)
            synthetic_features.append(features)
            synthetic_labels.append(1)  # deceptive
            
            if len(synthetic_features) >= num_examples:
                break
        
        if len(synthetic_features) >= num_examples:
            break
    
    return synthetic_features[:num_examples], synthetic_labels[:num_examples]

def balance_dataset(features_list, labels):
    """Balance the dataset by oversampling minority class."""
    df = pd.DataFrame(features_list)
    df['label'] = labels
    
    # Separate classes
    truthful = df[df['label'] == 0]
    deceptive = df[df['label'] == 1]
    
    print(f"Original distribution - Truthful: {len(truthful)}, Deceptive: {len(deceptive)}")
    
    # If deceptive examples are much fewer, oversample them
    if len(deceptive) < len(truthful) * 0.3:  # Less than 30% deceptive
        # Oversample deceptive examples
        target_deceptive_count = int(len(truthful) * 0.4)  # Target 40% deceptive
        deceptive_oversampled = resample(deceptive, 
                                       replace=True,
                                       n_samples=target_deceptive_count,
                                       random_state=42)
        
        # Combine classes
        balanced = pd.concat([truthful, deceptive_oversampled])
    else:
        balanced = df
    
    # Shuffle
    balanced = balanced.sample(frac=1, random_state=42).reset_index(drop=True)
    
    balanced_labels = balanced['label'].values
    balanced_features = balanced.drop('label', axis=1).values
    
    print(f"Balanced distribution - Truthful: {np.sum(balanced_labels == 0)}, Deceptive: {np.sum(balanced_labels == 1)}")
    
    return balanced_features, balanced_labels

def train_improved_model():
    """Train an improved deception detection model."""
    print("Training improved deception detection model...")
    
    # Initialize feature extractor
    feature_extractor = DeceptionFeatureExtractor()
    
    # Load training data
    train_data = load_jsonl_data('../data/train.jsonl')
    if not train_data:
        print("No training data found. Creating synthetic dataset...")
        # Create a minimal synthetic dataset for demonstration
        train_data = []
    
    # Extract features from real data
    if train_data:
        features_list, labels = extract_features_from_conversations(train_data, feature_extractor)
        print(f"Extracted {len(features_list)} examples from training data")
    else:
        features_list, labels = [], []
    
    # Add synthetic deceptive examples to balance the dataset
    synthetic_features, synthetic_labels = create_synthetic_deceptive_examples(feature_extractor, 100)
    features_list.extend(synthetic_features)
    labels.extend(synthetic_labels)
    
    print(f"Total examples after adding synthetic data: {len(features_list)}")
    
    if len(features_list) == 0:
        print("No features extracted. Cannot train model.")
        return
    
    # Convert to DataFrame for easier handling
    feature_names = list(features_list[0].keys())
    feature_matrix = np.array([[features[name] for name in feature_names] for features in features_list])
    
    # Handle missing values
    feature_matrix = np.nan_to_num(feature_matrix, nan=0.0, posinf=1e10, neginf=-1e10)
    
    # Balance the dataset
    feature_matrix, labels = balance_dataset(features_list, labels)
    
    print(f"Final dataset shape: {feature_matrix.shape}")
    print(f"Label distribution: {np.bincount(labels)}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        feature_matrix, labels, test_size=0.2, random_state=42, stratify=labels
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Feature selection
    selector = SelectKBest(f_classif, k=min(20, X_train_scaled.shape[1]))
    X_train_selected = selector.fit_transform(X_train_scaled, y_train)
    X_test_selected = selector.transform(X_test_scaled)
    
    print(f"Selected {X_train_selected.shape[1]} features")
    
    # Train multiple models and choose the best
    models = {
        'logistic_regression': LogisticRegression(random_state=42, class_weight='balanced', max_iter=1000),
        'random_forest': RandomForestClassifier(random_state=42, class_weight='balanced', n_estimators=100),
    }
    
    best_model = None
    best_score = 0
    best_model_name = ""
    
    for name, model in models.items():
        # Cross-validation
        cv_scores = cross_val_score(model, X_train_selected, y_train, cv=5, scoring='roc_auc')
        mean_score = np.mean(cv_scores)
        
        print(f"{name} CV AUC: {mean_score:.3f} (+/- {np.std(cv_scores) * 2:.3f})")
        
        if mean_score > best_score:
            best_score = mean_score
            best_model = model
            best_model_name = name
    
    # Train the best model
    print(f"Training best model: {best_model_name}")
    best_model.fit(X_train_selected, y_train)
    
    # Evaluate
    y_pred = best_model.predict(X_test_selected)
    y_pred_proba = best_model.predict_proba(X_test_selected)[:, 1]
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Truthful', 'Deceptive']))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    print(f"\nROC AUC Score: {roc_auc_score(y_test, y_pred_proba):.3f}")
    
    # Save the model
    model_data = {
        'model': best_model,
        'scaler': scaler,
        'feature_selector': selector,
        'feature_names': feature_names,
        'feature_extractor': feature_extractor
    }
    
    model_filename = 'balanced_deception_model.joblib'
    joblib.dump(model_data, model_filename)
    print(f"\nModel saved as {model_filename}")
    
    # Also save as the default model
    default_filename = 'deception_model_logistic_regression.joblib'
    joblib.dump(model_data, default_filename)
    print(f"Model also saved as {default_filename} (default)")
    
    return model_data

if __name__ == "__main__":
    train_improved_model()
