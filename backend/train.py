"""
Training script for the Deception Detection Model
"""

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import json
import numpy as np
from typing import List, Dict
import os
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from model import DeceptionDetectionModel, load_jsonl_data, extract_features_from_conversation
from transformers import BertTokenizer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DeceptionDataset(Dataset):
    """Dataset class for deception detection training"""
    
    def __init__(self, features: List[Dict], tokenizer, max_length: int = 512):
        self.features = features
        self.tokenizer = tokenizer
        self.max_length = max_length
        
    def __len__(self):
        return len(self.features)
    
    def __getitem__(self, idx):
        feature = self.features[idx]
        text = feature['text']
        label = feature['label']
        
        # Tokenize text
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }

class DeceptionTrainer:
    """Trainer class for the deception detection model"""
    
    def __init__(self, 
                 model: DeceptionDetectionModel,
                 train_dataloader: DataLoader,
                 val_dataloader: DataLoader,
                 device: str = None,
                 learning_rate: float = 2e-5,
                 weight_decay: float = 0.01):
        
        self.model = model
        self.train_dataloader = train_dataloader
        self.val_dataloader = val_dataloader
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        
        self.model.to(self.device)
        
        # Optimizer and loss function
        self.optimizer = AdamW(
            self.model.parameters(),
            lr=learning_rate,
            weight_decay=weight_decay
        )
        self.criterion = nn.CrossEntropyLoss()
        
        # Training history
        self.train_losses = []
        self.val_losses = []
        self.val_accuracies = []
        
    def train_epoch(self) -> float:
        """Train for one epoch"""
        self.model.train()
        total_loss = 0
        
        for batch in tqdm(self.train_dataloader, desc="Training"):
            # Move batch to device
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = batch['labels'].to(self.device)
            
            # Forward pass
            outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
            loss = self.criterion(outputs['logits'], labels)
            
            # Backward pass
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(self.train_dataloader)
        return avg_loss
    
    def validate(self) -> Tuple[float, float, Dict[str, float]]:
        """Validate the model"""
        self.model.eval()
        total_loss = 0
        all_predictions = []
        all_labels = []
        
        with torch.no_grad():
            for batch in tqdm(self.val_dataloader, desc="Validation"):
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['labels'].to(self.device)
                
                outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
                loss = self.criterion(outputs['logits'], labels)
                
                total_loss += loss.item()
                
                # Get predictions
                predictions = torch.argmax(outputs['logits'], dim=-1)
                all_predictions.extend(predictions.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        avg_loss = total_loss / len(self.val_dataloader)
        accuracy = accuracy_score(all_labels, all_predictions)
        
        # Calculate additional metrics
        precision, recall, f1, _ = precision_recall_fscore_support(
            all_labels, all_predictions, average='binary'
        )
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1
        }
        
        return avg_loss, accuracy, metrics
    
    def train(self, num_epochs: int = 5, save_path: str = 'best_model.pth'):
        """Train the model"""
        best_val_loss = float('inf')
        
        logger.info(f"Starting training for {num_epochs} epochs...")
        logger.info(f"Device: {self.device}")
        
        for epoch in range(num_epochs):
            logger.info(f"\nEpoch {epoch + 1}/{num_epochs}")
            
            # Train
            train_loss = self.train_epoch()
            self.train_losses.append(train_loss)
            
            # Validate
            val_loss, val_accuracy, metrics = self.validate()
            self.val_losses.append(val_loss)
            self.val_accuracies.append(val_accuracy)
            
            logger.info(f"Train Loss: {train_loss:.4f}")
            logger.info(f"Val Loss: {val_loss:.4f}")
            logger.info(f"Val Accuracy: {val_accuracy:.4f}")
            logger.info(f"Val F1: {metrics['f1']:.4f}")
            
            # Save best model
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                self.save_model(save_path, epoch, metrics)
                logger.info(f"New best model saved with val_loss: {val_loss:.4f}")
        
        logger.info("Training completed!")
        return self.train_losses, self.val_losses, self.val_accuracies
    
    def save_model(self, path: str, epoch: int, metrics: Dict[str, float]):
        """Save model checkpoint"""
        torch.save({
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'metrics': metrics
        }, path)
    
    def plot_training_history(self, save_path: str = 'training_history.png'):
        """Plot training history"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Loss plot
        ax1.plot(self.train_losses, label='Train Loss')
        ax1.plot(self.val_losses, label='Validation Loss')
        ax1.set_title('Training and Validation Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.legend()
        
        # Accuracy plot
        ax2.plot(self.val_accuracies, label='Validation Accuracy')
        ax2.set_title('Validation Accuracy')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy')
        ax2.legend()
        
        plt.tight_layout()
        plt.savefig(save_path)
        plt.show()

def prepare_data(data_dir: str = '../data') -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """Prepare training, validation, and test data"""
    
    # Load conversation data
    train_conversations = load_jsonl_data(os.path.join(data_dir, 'train.jsonl'))
    val_conversations = load_jsonl_data(os.path.join(data_dir, 'validation.jsonl'))
    test_conversations = load_jsonl_data(os.path.join(data_dir, 'test.jsonl'))
    
    # Load single examples if available
    single_examples = load_jsonl_data(os.path.join(data_dir, 'single_examples.jsonl'))
    
    # Extract features from conversations
    train_features = []
    val_features = []
    test_features = []
    
    for conv in train_conversations:
        if 'game_id' in conv:  # It's a conversation
            train_features.extend(extract_features_from_conversation(conv))
        else:  # It's a single example
            train_features.append(conv)
    
    for conv in val_conversations:
        if 'game_id' in conv:  # It's a conversation
            val_features.extend(extract_features_from_conversation(conv))
        else:  # It's a single example
            val_features.append(conv)
        
    for conv in test_conversations:
        if 'game_id' in conv:  # It's a conversation
            test_features.extend(extract_features_from_conversation(conv))
        else:  # It's a single example
            test_features.append(conv)
    
    # Add single examples to training data
    train_features.extend(single_examples)
    
    # If validation/test sets are empty, split from training data
    if not val_features and train_features:
        # Shuffle training data first
        import random
        random.shuffle(train_features)
        
        total_size = len(train_features)
        train_size = int(0.8 * total_size)
        val_size = int(0.1 * total_size)
        
        val_features = train_features[train_size:train_size + val_size]
        test_features = train_features[train_size + val_size:]
        train_features = train_features[:train_size]
    
    # Ensure balanced dataset
    train_features = balance_dataset(train_features)
    val_features = balance_dataset(val_features) if val_features else []
    
    logger.info(f"Training samples: {len(train_features)}")
    logger.info(f"Validation samples: {len(val_features)}")
    logger.info(f"Test samples: {len(test_features)}")
    
    # Print class distribution
    if train_features:
        truthful_count = sum(1 for f in train_features if f.get('label', 0) == 0)
        deceptive_count = sum(1 for f in train_features if f.get('label', 0) == 1)
        logger.info(f"Training set - Truthful: {truthful_count}, Deceptive: {deceptive_count}")
    
    return train_features, val_features, test_features

def balance_dataset(features: List[Dict]) -> List[Dict]:
    """Balance the dataset to have equal truthful and deceptive examples"""
    if not features:
        return features
    
    truthful = [f for f in features if f.get('label', 0) == 0]
    deceptive = [f for f in features if f.get('label', 0) == 1]
    
    # Balance by taking minimum count of both classes
    min_count = min(len(truthful), len(deceptive))
    
    if min_count == 0:
        return features  # Return as-is if one class is missing
    
    import random
    random.shuffle(truthful)
    random.shuffle(deceptive)
    
    balanced = truthful[:min_count] + deceptive[:min_count]
    random.shuffle(balanced)
    
    return balanced

def main():
    """Main training function"""
    
    # Set random seeds for reproducibility
    torch.manual_seed(42)
    np.random.seed(42)
    
    # Prepare data
    train_features, val_features, test_features = prepare_data()
    
    if not train_features:
        logger.error("No training data available. Please provide training data.")
        return
    
    # Initialize tokenizer
    tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
    
    # Create datasets
    train_dataset = DeceptionDataset(train_features, tokenizer)
    val_dataset = DeceptionDataset(val_features, tokenizer) if val_features else None
    
    # Create data loaders
    train_dataloader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    val_dataloader = DataLoader(val_dataset, batch_size=16) if val_dataset else None
    
    # Initialize model
    model = DeceptionDetectionModel()
    
    # Initialize trainer
    if val_dataloader:
        trainer = DeceptionTrainer(model, train_dataloader, val_dataloader)
        
        # Train the model
        train_losses, val_losses, val_accuracies = trainer.train(num_epochs=10)
        
        # Plot training history
        trainer.plot_training_history()
    else:
        logger.warning("No validation data available. Skipping training.")
    
    # Save final model
    os.makedirs('models', exist_ok=True)
    torch.save(model.state_dict(), 'models/deception_model.pth')
    logger.info("Model saved to models/deception_model.pth")

if __name__ == "__main__":
    main()
