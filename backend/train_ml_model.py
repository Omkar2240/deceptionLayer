import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve
from sklearn.feature_selection import SelectKBest, f_classif, RFE
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Tuple, Dict, Any
import warnings
warnings.filterwarnings('ignore')

from feature_extractor import DeceptionFeatureExtractor

class DeceptionMLTrainer:
    """
    Machine Learning trainer for deception detection.
    Trains and evaluates multiple algorithms to find the best performing model.
    """
    
    def __init__(self):
        self.feature_extractor = DeceptionFeatureExtractor()
        self.scaler = None
        self.feature_selector = None
        self.best_model = None
        self.feature_names = None
        self.model_performance = {}
        
    def load_and_process_data(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Load and process training and validation data."""
        print("Loading and processing data...")
        
        # Process training data
        X_train, y_train, feature_names = self.feature_extractor.process_dataset('../data/train.jsonl')
        print(f"Training data: {X_train.shape[0]} samples, {X_train.shape[1]} features")
        print(f"Training deceptive messages: {np.sum(y_train)} ({100*np.mean(y_train):.1f}%)")
        
        # Process validation data
        X_val, y_val, _ = self.feature_extractor.process_dataset('../data/validation.jsonl')
        print(f"Validation data: {X_val.shape[0]} samples, {X_val.shape[1]} features")
        print(f"Validation deceptive messages: {np.sum(y_val)} ({100*np.mean(y_val):.1f}%)")
        
        self.feature_names = feature_names
        return X_train, y_train, X_val, y_val
    
    def preprocess_features(self, X_train: np.ndarray, X_val: np.ndarray, 
                          y_train: np.ndarray, feature_selection: bool = True, k_features: int = 20) -> Tuple[np.ndarray, np.ndarray]:
        """Preprocess features with scaling and optional feature selection."""
        print("Preprocessing features...")
        
        # Handle missing values
        X_train = np.nan_to_num(X_train, nan=0.0, posinf=1e10, neginf=-1e10)
        X_val = np.nan_to_num(X_val, nan=0.0, posinf=1e10, neginf=-1e10)
        
        # Scale features
        self.scaler = RobustScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        
        # Feature selection
        if feature_selection and X_train.shape[1] > k_features:
            print(f"Selecting top {k_features} features...")
            self.feature_selector = SelectKBest(score_func=f_classif, k=min(k_features, X_train.shape[1]))
            X_train_scaled = self.feature_selector.fit_transform(X_train_scaled, y_train)
            X_val_scaled = self.feature_selector.transform(X_val_scaled)
            
            # Update feature names
            if self.feature_names:
                selected_features = self.feature_selector.get_support()
                self.feature_names = [name for i, name in enumerate(self.feature_names) if selected_features[i]]
                print(f"Selected features: {self.feature_names}")
        
        return X_train_scaled, X_val_scaled
    
    def train_models(self, X_train: np.ndarray, y_train: np.ndarray, 
                    X_val: np.ndarray, y_val: np.ndarray) -> Dict[str, Any]:
        """Train multiple models and evaluate their performance."""
        print("Training models...")
        
        # Define models to test
        models = {
            'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
            'Random Forest': RandomForestClassifier(random_state=42, n_estimators=100),
            'Gradient Boosting': GradientBoostingClassifier(random_state=42, n_estimators=100),
            'SVM': SVC(random_state=42, probability=True),
            'Naive Bayes': GaussianNB()
        }
        
        model_results = {}
        
        for model_name, model in models.items():
            print(f"\nTraining {model_name}...")
            
            # Train model
            model.fit(X_train, y_train)
            
            # Predictions
            y_train_pred = model.predict(X_train)
            y_val_pred = model.predict(X_val)
            y_val_proba = model.predict_proba(X_val)[:, 1] if hasattr(model, 'predict_proba') else y_val_pred
            
            # Evaluate
            train_accuracy = np.mean(y_train_pred == y_train)
            val_accuracy = np.mean(y_val_pred == y_val)
            val_auc = roc_auc_score(y_val, y_val_proba)
            
            # Cross-validation score
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='roc_auc')
            
            model_results[model_name] = {
                'model': model,
                'train_accuracy': train_accuracy,
                'val_accuracy': val_accuracy,
                'val_auc': val_auc,
                'cv_auc_mean': cv_scores.mean(),
                'cv_auc_std': cv_scores.std(),
                'y_val_pred': y_val_pred,
                'y_val_proba': y_val_proba
            }
            
            print(f"  Train Accuracy: {train_accuracy:.3f}")
            print(f"  Val Accuracy: {val_accuracy:.3f}")
            print(f"  Val AUC: {val_auc:.3f}")
            print(f"  CV AUC: {cv_scores.mean():.3f} (+/- {cv_scores.std() * 2:.3f})")
        
        self.model_performance = model_results
        return model_results
    
    def select_best_model(self, model_results: Dict[str, Any]) -> str:
        """Select the best performing model based on validation AUC."""
        best_model_name = max(model_results.keys(), key=lambda k: model_results[k]['val_auc'])
        self.best_model = model_results[best_model_name]['model']
        
        print(f"\nBest model: {best_model_name}")
        print(f"Best validation AUC: {model_results[best_model_name]['val_auc']:.3f}")
        
        return best_model_name
    
    def hyperparameter_tuning(self, X_train: np.ndarray, y_train: np.ndarray, 
                            model_name: str) -> Any:
        """Perform hyperparameter tuning for the best model."""
        print(f"\nPerforming hyperparameter tuning for {model_name}...")
        
        if model_name == 'Logistic Regression':
            param_grid = {
                'C': [0.1, 1, 10, 100],
                'penalty': ['l1', 'l2'],
                'solver': ['liblinear', 'saga']
            }
            base_model = LogisticRegression(random_state=42, max_iter=1000)
        elif model_name == 'Random Forest':
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [None, 10, 20],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            }
            base_model = RandomForestClassifier(random_state=42)
        elif model_name == 'Gradient Boosting':
            param_grid = {
                'n_estimators': [50, 100, 200],
                'learning_rate': [0.01, 0.1, 0.2],
                'max_depth': [3, 5, 7]
            }
            base_model = GradientBoostingClassifier(random_state=42)
        else:
            # Return the original model if no tuning defined
            return self.best_model
        
        # Grid search
        grid_search = GridSearchCV(
            base_model, 
            param_grid, 
            cv=5, 
            scoring='roc_auc', 
            n_jobs=-1, 
            verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        print(f"Best parameters: {grid_search.best_params_}")
        print(f"Best cross-validation AUC: {grid_search.best_score_:.3f}")
        
        return grid_search.best_estimator_
    
    def evaluate_final_model(self, model: Any, X_val: np.ndarray, y_val: np.ndarray) -> None:
        """Evaluate the final tuned model."""
        print("\nFinal Model Evaluation:")
        
        y_val_pred = model.predict(X_val)
        y_val_proba = model.predict_proba(X_val)[:, 1] if hasattr(model, 'predict_proba') else y_val_pred
        
        # Classification report
        print("\nClassification Report:")
        print(classification_report(y_val, y_val_pred))
        
        # Confusion Matrix
        cm = confusion_matrix(y_val, y_val_pred)
        print("\nConfusion Matrix:")
        print(cm)
        
        # AUC Score
        auc_score = roc_auc_score(y_val, y_val_proba)
        print(f"\nAUC Score: {auc_score:.3f}")
        
        # Feature importance (if available)
        if hasattr(model, 'feature_importances_') and self.feature_names:
            feature_importance = pd.DataFrame({
                'feature': self.feature_names,
                'importance': model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            print("\nTop 10 Most Important Features:")
            print(feature_importance.head(10))
        elif hasattr(model, 'coef_') and self.feature_names:
            feature_importance = pd.DataFrame({
                'feature': self.feature_names,
                'importance': np.abs(model.coef_[0])
            }).sort_values('importance', ascending=False)
            
            print("\nTop 10 Most Important Features:")
            print(feature_importance.head(10))
    
    def save_model(self, model: Any, model_name: str) -> None:
        """Save the trained model and preprocessing components."""
        model_data = {
            'model': model,
            'scaler': self.scaler,
            'feature_selector': self.feature_selector,
            'feature_names': self.feature_names,
            'feature_extractor': self.feature_extractor
        }
        
        filename = f'deception_model_{model_name.lower().replace(" ", "_")}.joblib'
        joblib.dump(model_data, filename)
        print(f"\nModel saved as: {filename}")
    
    def train_complete_pipeline(self) -> None:
        """Run the complete training pipeline."""
        print("Starting Deception Detection Model Training Pipeline")
        print("=" * 60)
        
        # Load data
        X_train, y_train, X_val, y_val = self.load_and_process_data()
        
        if X_train.size == 0:
            print("No training data found!")
            return
        
        # Preprocess features
        X_train_processed, X_val_processed = self.preprocess_features(X_train, X_val, y_train)
        
        # Train models
        model_results = self.train_models(X_train_processed, y_train, X_val_processed, y_val)
        
        # Select best model
        best_model_name = self.select_best_model(model_results)
        
        # Hyperparameter tuning
        tuned_model = self.hyperparameter_tuning(X_train_processed, y_train, best_model_name)
        
        # Final evaluation
        self.evaluate_final_model(tuned_model, X_val_processed, y_val)
        
        # Save model
        self.save_model(tuned_model, best_model_name)
        
        print("\nTraining pipeline completed!")

if __name__ == "__main__":
    trainer = DeceptionMLTrainer()
    trainer.train_complete_pipeline()
