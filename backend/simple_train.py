#!/usr/bin/env python3
"""
Simple ML training script for deception detection
"""

import json
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib

def load_jsonl_data(file_path):
    """Load JSONL data and extract features and labels."""
    messages = []
    labels = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line.strip())
            for i, message in enumerate(data['messages']):
                messages.append(message)
                
                # Extract label - using sender_labels
                if i < len(data['sender_labels']):
                    label = data['sender_labels'][i]
                    if isinstance(label, bool):
                        labels.append(1 if label else 0)  # True = truthful (0), False = deceptive (1)
                    elif isinstance(label, str):
                        if label.lower() == 'true':
                            labels.append(0)  # truthful
                        elif label.lower() == 'false':
                            labels.append(1)  # deceptive
                        else:  # NOANNOTATION
                            labels.append(0)  # default to truthful
                    else:
                        labels.append(0)
                else:
                    labels.append(0)
    
    return messages, labels

def extract_simple_features(message):
    """Extract simple text features."""
    words = message.lower().split()
    
    # Basic features
    features = [
        len(message),  # character count
        len(words),    # word count
        len(words) / len(message) if len(message) > 0 else 0,  # word density
        message.count('!'),  # exclamation marks
        message.count('?'),  # question marks
        message.count('.'),  # periods
    ]
    
    # Deception indicators
    uncertain_words = ['maybe', 'perhaps', 'might', 'could', 'probably', 'think']
    certain_words = ['definitely', 'absolutely', 'certainly', 'surely', 'always', 'never']
    
    features.extend([
        sum(1 for word in uncertain_words if word in words),
        sum(1 for word in certain_words if word in words),
    ])
    
    return features

def main():
    print("Loading training data...")
    train_messages, train_labels = load_jsonl_data('../data/train.jsonl')
    print(f"Training messages: {len(train_messages)}")
    print(f"Deceptive messages: {sum(train_labels)} ({100*sum(train_labels)/len(train_labels):.1f}%)")
    
    print("Loading validation data...")
    val_messages, val_labels = load_jsonl_data('../data/validation.jsonl')
    print(f"Validation messages: {len(val_messages)}")
    print(f"Deceptive messages: {sum(val_labels)} ({100*sum(val_labels)/len(val_labels):.1f}%)")
    
    # Extract features
    print("Extracting features...")
    X_train = np.array([extract_simple_features(msg) for msg in train_messages])
    X_val = np.array([extract_simple_features(msg) for msg in val_messages])
    y_train = np.array(train_labels)
    y_val = np.array(val_labels)
    
    print(f"Feature matrix shape: {X_train.shape}")
    
    # Scale features
    print("Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    
    # Train models
    models = {
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Random Forest': RandomForestClassifier(random_state=42, n_estimators=100)
    }
    
    best_model = None
    best_score = 0
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        model.fit(X_train_scaled, y_train)
        
        # Predictions
        y_train_pred = model.predict(X_train_scaled)
        y_val_pred = model.predict(X_val_scaled)
        
        train_acc = np.mean(y_train_pred == y_train)
        val_acc = np.mean(y_val_pred == y_val)
        
        print(f"  Training accuracy: {train_acc:.3f}")
        print(f"  Validation accuracy: {val_acc:.3f}")
        
        if hasattr(model, 'predict_proba'):
            y_val_proba = model.predict_proba(X_val_scaled)[:, 1]
            val_auc = roc_auc_score(y_val, y_val_proba)
            print(f"  Validation AUC: {val_auc:.3f}")
            
            if val_auc > best_score:
                best_score = val_auc
                best_model = model
        else:
            if val_acc > best_score:
                best_score = val_acc
                best_model = model
    
    # Save best model
    print(f"\nSaving best model (score: {best_score:.3f})")
    model_data = {
        'model': best_model,
        'scaler': scaler,
        'feature_names': ['char_count', 'word_count', 'word_density', 'exclamations', 
                         'questions', 'periods', 'uncertain_words', 'certain_words']
    }
    joblib.dump(model_data, 'simple_deception_model.joblib')
    
    # Final evaluation
    y_val_pred = best_model.predict(X_val_scaled)
    print("\nFinal Model Performance:")
    print(classification_report(y_val, y_val_pred))

if __name__ == "__main__":
    main()
