from flask import Flask, request, jsonify
from flask_cors import CORS
from model import DeceptionDetectionModel
import json
import logging
import traceback
import os
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configure CORS with specific origins
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})

# Initialize the deception detection model
deception_model = DeceptionDetectionModel()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': deception_model.model is not None,
        'prediction_method': 'ml_model' if deception_model.model is not None else 'rule_based'
    })

@app.route('/analyze', methods=['POST'])
def analyze_text():
    """
    Analyze text for deception
    
    Expected JSON payload:
    {
        "text": "Your message text here"
    }
    """
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text']
        
        # Get prediction
        result = deception_model.predict(text)
        
        response = {
            'text': text,
            'prediction': result.get('prediction', 'unknown'),
            'confidence': result.get('confidence', 0.0),
            'deception_probability': result.get('deception_probability', 0.0),
            'features': result.get('features', {}),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error in text analysis: {e}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/batch-analyze', methods=['POST'])
def batch_analyze():
    """
    Analyze multiple texts in a single request
    
    Expected JSON payload:
    {
        "texts": ["text 1", "text 2", "text 3"]
    }
    """
    try:
        data = request.get_json()
        if not data or 'texts' not in data:
            return jsonify({'error': 'No texts provided'}), 400
        
        texts = data['texts']
        if not isinstance(texts, list):
            return jsonify({'error': 'Texts must be a list'}), 400
        
        results = []
        for i, text in enumerate(texts):
            try:
                if not text or not text.strip():
                    results.append({
                        'index': i,
                        'text': text,
                        'error': 'Empty text provided'
                    })
                    continue
                
                result = deception_model.predict(text.strip())
                results.append({
                    'index': i,
                    'text': text,
                    'prediction': result.get('prediction', 'unknown'),
                    'confidence': result.get('confidence', 0.0),
                    'deception_probability': result.get('deception_probability', 0.0),
                    'features': result.get('features', {})
                })
                
            except Exception as text_error:
                results.append({
                    'index': i,
                    'text': text,
                    'error': str(text_error)
                })
        
        # Calculate summary statistics
        valid_results = [r for r in results if 'prediction' in r]
        
        summary = {
            'total_analyzed': len(valid_results),
            'deceptive_count': len([r for r in valid_results if r.get('prediction') == 'deceptive']),
            'truthful_count': len([r for r in valid_results if r.get('prediction') == 'truthful']),
            'avg_deception_probability': sum(r.get('deception_probability', 0) for r in valid_results) / len(valid_results) if valid_results else 0,
            'avg_confidence': sum(r.get('confidence', 0) for r in valid_results) / len(valid_results) if valid_results else 0,
            'errors': len([r for r in results if 'error' in r]),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify({
            'results': results,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error in batch analysis: {e}")
        return jsonify({'error': f'Batch analysis failed: {str(e)}'}), 500

@app.route('/model-info', methods=['GET'])
def model_info():
    """Get information about the loaded model"""
    try:
        info = {
            'model_loaded': deception_model.model is not None,
            'model_type': type(deception_model.model).__name__ if deception_model.model else 'Rule-based',
            'version': '1.0.0',
            'features': deception_model.feature_names if hasattr(deception_model, 'feature_names') and deception_model.feature_names else [],
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(info)
        
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        return jsonify({
            'error': f'Failed to get model info: {str(e)}'
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("Starting Deception Detection API...")
    print(f"Model loaded: {deception_model.model is not None}")
    print(f"Prediction method: {'ML model' if deception_model.model is not None else 'Rule-based fallback'}")
    
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
