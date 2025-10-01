from flask import Flask, render_template, request, jsonify
import torch
from PIL import Image
import io
import base64
import os
from open_clip import create_model_from_pretrained, get_tokenizer
import numpy as np

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Global variables for model
model = None
preprocess = None
tokenizer = None
device = None

def load_model():
    """Load the BiomedCLIP model"""
    global model, preprocess, tokenizer, device
    
    try:
        print("Loading BiomedCLIP model...")
        device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')
        print(f"Using device: {device}")
        
        # Load the model and config files from the Hugging Face Hub
        print("Downloading model (this may take a few minutes on first run)...")
        model, preprocess = create_model_from_pretrained(
            'hf-hub:microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224'
        )
        tokenizer = get_tokenizer(
            'hf-hub:microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224'
        )
        
        model.to(device)
        model.eval()
        print("Model loaded successfully!")
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        print("Make sure you have internet connection for model download")
        return False

def generate_detailed_answer(predictions, question):
    """Generate a detailed answer based on predictions and user question"""
    if not predictions:
        return "I couldn't analyze the image properly. Please try with a clearer medical image."
    
    top_prediction = predictions[0]
    top_label = top_prediction['label'].lower()
    confidence = top_prediction['confidence']
    question_lower = question.lower()
    
    # Generate contextual responses based on question type and predictions
    if any(word in question_lower for word in ['normal', 'okay', 'fine', 'healthy']):
        if 'normal' in top_label or 'healthy' in top_label:
            if confidence > 0.7:
                return f"✅ Based on the analysis, this appears to be **normal/healthy** with {confidence*100:.1f}% confidence. The image shows typical characteristics of healthy tissue or normal medical imaging findings."
            else:
                return f"⚠️ The analysis suggests this might be normal, but with moderate confidence ({confidence*100:.1f}%). I recommend consulting with a medical professional for a definitive assessment."
        else:
            if confidence > 0.6:
                return f"⚠️ The analysis indicates potential **abnormalities** with {confidence*100:.1f}% confidence. The findings suggest: **{top_prediction['label']}**. Please consult a healthcare professional for proper evaluation."
            else:
                return f"❓ The analysis is inconclusive ({confidence*100:.1f}% confidence). The image quality or type might not be optimal for accurate assessment. Consider retaking the image or consulting a medical professional."
    
    elif any(word in question_lower for word in ['disease', 'cancer', 'tumor', 'abnormal', 'problem']):
        if any(word in top_label for word in ['cancer', 'tumor', 'malignant', 'disease', 'abnormal']):
            if confidence > 0.7:
                return f"🚨 **Important**: The analysis suggests potential concerning findings with {confidence*100:.1f}% confidence: **{top_prediction['label']}**. This requires immediate medical attention. Please consult an oncologist or specialist as soon as possible."
            else:
                return f"⚠️ The analysis shows some concerning patterns ({confidence*100:.1f}% confidence) suggesting: **{top_prediction['label']}**. While not definitive, this warrants medical evaluation. Please see a healthcare provider promptly."
        else:
            if confidence > 0.7:
                return f"✅ Good news! The analysis shows **no obvious signs of serious disease** with {confidence*100:.1f}% confidence. The findings appear more consistent with: **{top_prediction['label']}**. However, regular medical check-ups are always recommended."
            else:
                return f"❓ The analysis doesn't show clear signs of serious disease, but confidence is moderate ({confidence*100:.1f}%). For peace of mind and proper assessment, consulting with a healthcare professional is recommended."
    
    elif any(word in question_lower for word in ['fracture', 'broken', 'bone']):
        if any(word in top_label for word in ['fracture', 'broken', 'injury']):
            if confidence > 0.7:
                return f"🚨 **Potential Bone Injury Detected**: The analysis suggests a possible **{top_prediction['label']}** with {confidence*100:.1f}% confidence. Immediate medical attention is recommended for proper X-ray evaluation and treatment."
            else:
                return f"⚠️ There might be bone-related issues ({confidence*100:.1f}% confidence): **{top_prediction['label']}**. Please have this evaluated by a medical professional or orthopedic specialist."
        else:
            if confidence > 0.7:
                return f"✅ The bone structure appears **normal** based on the analysis ({confidence*100:.1f}% confidence). No obvious signs of fractures detected. Findings suggest: **{top_prediction['label']}**."
            else:
                return f"❓ No clear signs of fracture detected, but analysis confidence is moderate ({confidence*100:.1f}%). If you're experiencing pain or discomfort, please consult a healthcare provider."
    
    elif any(word in question_lower for word in ['skin', 'melanoma', 'mole', 'lesion']):
        if any(word in top_label for word in ['melanoma', 'malignant', 'cancer']):
            if confidence > 0.7:
                return f"🚨 **Urgent**: The analysis suggests potential **{top_prediction['label']}** with {confidence*100:.1f}% confidence. This requires immediate dermatological evaluation. Please see a dermatologist or oncologist as soon as possible."
            else:
                return f"⚠️ The analysis shows some concerning features ({confidence*100:.1f}% confidence) suggesting: **{top_prediction['label']}**. Please have this evaluated by a dermatologist promptly for proper diagnosis."
        elif 'benign' in top_label or 'normal' in top_label:
            if confidence > 0.7:
                return f"✅ The skin lesion appears **benign/normal** based on the analysis ({confidence*100:.1f}% confidence). Findings suggest: **{top_prediction['label']}**. However, regular skin checks are important."
            else:
                return f"❓ The lesion appears relatively benign, but confidence is moderate ({confidence*100:.1f}%). For proper assessment and peace of mind, consider seeing a dermatologist."
        else:
            return f"⚠️ The analysis suggests: **{top_prediction['label']}** with {confidence*100:.1f}% confidence. For any skin concerns, it's best to have a dermatologist examine the lesion in person."
    
    else:
        # General medical question
        if confidence > 0.8:
            return f"📋 **Analysis Result**: Based on the medical image, this appears to be **{top_prediction['label']}** with high confidence ({confidence*100:.1f}%). This finding suggests specific medical characteristics that should be reviewed by a healthcare professional."
        elif confidence > 0.6:
            return f"📋 **Analysis Result**: The image most likely shows **{top_prediction['label']}** with {confidence*100:.1f}% confidence. While this provides useful information, professional medical interpretation is recommended for accurate diagnosis."
        else:
            return f"❓ **Inconclusive Analysis**: The analysis suggests **{top_prediction['label']}** but with lower confidence ({confidence*100:.1f}%). The image might need better quality or professional medical interpretation for accurate assessment."
    
    # Fallback response
    return f"📋 Based on the analysis, this appears to be **{top_prediction['label']}** with {confidence*100:.1f}% confidence. Please consult with a healthcare professional for proper medical interpretation."

def predict_image(image, custom_question=None):
    """Predict the medical image type or answer custom question"""
    global model, preprocess, tokenizer, device
    
    if model is None:
        return {"error": "Model not loaded"}
    
    try:
        if custom_question and custom_question.strip():
            # Use custom question for analysis
            template = ''
            # Convert question to analysis labels
            question_lower = custom_question.lower()
            
            if any(word in question_lower for word in ['normal', 'healthy', 'okay', 'fine', 'good']):
                labels = [
                    'normal chest X-ray',
                    'healthy tissue',
                    'normal bone X-ray',
                    'healthy skin',
                    'normal MRI scan',
                    'abnormal chest X-ray',
                    'diseased tissue',
                    'fractured bone',
                    'skin lesion',
                    'abnormal MRI scan'
                ]
            elif any(word in question_lower for word in ['disease', 'cancer', 'tumor', 'abnormal', 'problem']):
                labels = [
                    'cancerous tissue',
                    'tumor',
                    'diseased tissue',
                    'abnormal findings',
                    'pathological condition',
                    'malignant lesion',
                    'inflammatory condition',
                    'infection',
                    'normal tissue',
                    'healthy condition'
                ]
            elif any(word in question_lower for word in ['fracture', 'broken', 'bone']):
                labels = [
                    'bone fracture',
                    'broken bone',
                    'normal bone',
                    'bone injury',
                    'joint problem',
                    'arthritis',
                    'osteoporosis',
                    'bone tumor',
                    'healthy bone',
                    'bone deformity'
                ]
            elif any(word in question_lower for word in ['skin', 'melanoma', 'mole', 'lesion']):
                labels = [
                    'malignant melanoma',
                    'benign skin lesion',
                    'skin cancer',
                    'normal skin',
                    'atypical mole',
                    'basal cell carcinoma',
                    'squamous cell carcinoma',
                    'dermatitis',
                    'healthy skin',
                    'suspicious lesion'
                ]
            else:
                # General medical analysis
                labels = [
                    'normal medical image',
                    'abnormal medical image',
                    'pathological condition',
                    'healthy tissue or organ',
                    'disease present',
                    'requires medical attention',
                    'benign condition',
                    'malignant condition',
                    'inflammatory condition',
                    'degenerative condition'
                ]
        else:
            # Define standard medical image categories
            template = 'this is a photo of '
            labels = [
                'adenocarcinoma histopathology',
                'brain MRI',
                'covid line chart',
                'squamous cell carcinoma histopathology',
                'immunohistochemistry histopathology',
                'bone X-ray',
                'chest X-ray',
                'pie chart',
                'hematoxylin and eosin histopathology',
                'skin lesion',
                'melanoma',
                'dermatology image',
                'CT scan',
                'ultrasound image',
                'mammography',
                'normal tissue',
                'abnormal tissue'
            ]
        
        context_length = 256
        
        # Preprocess the image
        image_tensor = preprocess(image).unsqueeze(0).to(device)
        texts = tokenizer([template + l for l in labels], context_length=context_length).to(device)
        
        with torch.no_grad():
            image_features, text_features, logit_scale = model(image_tensor, texts)
            logits = (logit_scale * image_features @ text_features.t()).detach().softmax(dim=-1)
            sorted_indices = torch.argsort(logits, dim=-1, descending=True)
            
            logits = logits.cpu().numpy()
            sorted_indices = sorted_indices.cpu().numpy()
        
        # Get top 5 predictions
        predictions = []
        for i in range(min(5, len(labels))):
            idx = sorted_indices[0][i]
            predictions.append({
                'label': labels[idx],
                'confidence': float(logits[0][idx])
            })
        
        # Generate detailed answer if custom question was asked
        answer = None
        if custom_question and custom_question.strip():
            answer = generate_detailed_answer(predictions, custom_question)
        
        return {
            'predictions': predictions,
            'answer': answer,
            'question': custom_question if custom_question else None
        }
        
    except Exception as e:
        return {'error': f'Prediction error: {str(e)}'}

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Handle image prediction"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'})
    
    if file:
        try:
            # Read and process the image
            image = Image.open(io.BytesIO(file.read()))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Get custom question if provided
            custom_question = request.form.get('question', '').strip()
            
            # Get prediction
            result = predict_image(image, custom_question)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'error': f'Error processing image: {str(e)}'})

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'device': str(device) if device else 'unknown'
    })

if __name__ == '__main__':
    print("Starting Medical Image Prediction Website...")
    
    # Load model on startup
    model_loaded = load_model()
    
    if not model_loaded:
        print("Warning: Model failed to load. The application will start but predictions won't work.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)