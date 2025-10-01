# Medical Image Prediction Website

A simple web application for medical image analysis using the BiomedCLIP model from Microsoft. This application can classify various medical images including X-rays, MRIs, histopathology images, and skin lesions.

## Features

- 🖼️ **Drag & Drop Interface**: Easy image upload with drag-and-drop functionality
- 🏥 **Medical Image Classification**: Supports various medical image types:
  - X-ray images (chest, bone)
  - MRI scans (brain)
  - Histopathology images
  - CT scans
  - Skin lesions and dermatology images
  - Ultrasound images
- 🎯 **AI-Powered Analysis**: Uses the BiomedCLIP model for accurate predictions
- 📊 **Confidence Scores**: Shows prediction confidence for each classification
- 📱 **Responsive Design**: Works on desktop and mobile devices

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up your Hugging Face token** (optional but recommended):
   - Create a `.env` file in the project directory
   - Add your token: `HF_TOKEN=your_hugging_face_token_here`

## Usage

1. **Start the Flask application**:
```bash
python app.py
```

2. **Open your web browser** and navigate to:
```
http://localhost:5000
```

3. **Upload a medical image**:
   - Drag and drop an image onto the upload area, or
   - Click "Choose Image" to browse for a file

4. **Get predictions**:
   - Click "Analyze Image" to get AI-powered predictions
   - View the top 5 most likely classifications with confidence scores

## Supported Image Types

The application can analyze various medical image types:

- **Histopathology**: Adenocarcinoma, squamous cell carcinoma, immunohistochemistry, H&E staining
- **Radiology**: X-rays (chest, bone), MRI (brain), CT scans
- **Dermatology**: Skin lesions, melanoma detection
- **Other**: Ultrasound images, mammography, and more

## Technical Details

- **Backend**: Flask web framework
- **AI Model**: Microsoft BiomedCLIP-PubMedBERT_256-vit_base_patch16_224
- **Frontend**: HTML5, CSS3, JavaScript with modern responsive design
- **Image Processing**: PIL (Python Imaging Library)
- **Deep Learning**: PyTorch with OpenCLIP

## API Endpoints

- `GET /`: Main web interface
- `POST /predict`: Image prediction endpoint
- `GET /health`: Health check and model status

## Model Information

This application uses the BiomedCLIP model developed by Microsoft Research:

**Citation**:
```
@misc{https://doi.org/10.48550/arXiv.2303.00915,
  doi = {10.48550/ARXIV.2303.00915},
  url = {https://arxiv.org/abs/2303.00915},
  author = {Zhang, Sheng and Xu, Yanbo and Usuyama, Naoto and Bagga, Jaspreet and Tinn, Robert and Preston, Sam and Rao, Rajesh and Wei, Mu and Valluri, Naveen and Wong, Cliff and Lungren, Matthew and Naumann, Tristan and Poon, Hoifung},
  title = {Large-Scale Domain-Specific Pretraining for Biomedical Vision-Language Processing},
  publisher = {arXiv},
  year = {2023},
}
```

## Important Notes

⚠️ **Disclaimer**: This application is for research and educational purposes only. It should not be used for actual medical diagnosis or clinical decision-making. Always consult with qualified healthcare professionals for medical advice.

## System Requirements

- Python 3.8 or higher
- 4GB+ RAM recommended
- GPU support optional (CUDA) for faster inference
- Internet connection for initial model download

## Troubleshooting

1. **Model loading issues**: 
   - Ensure you have a stable internet connection for the initial model download
   - Check that you have sufficient disk space (model is ~1GB)

2. **Memory issues**:
   - The model requires significant memory. Consider using a machine with 8GB+ RAM
   - If using GPU, ensure sufficient VRAM

3. **Slow predictions**:
   - First prediction may be slower due to model initialization
   - Consider using a GPU for faster inference

## Development

To modify or extend this application:

1. **Model configuration**: Edit the `load_model()` function in `app.py`
2. **UI customization**: Modify `templates/index.html`
3. **Add new image categories**: Update the `labels` list in the `predict_image()` function

## License

This project uses the BiomedCLIP model which has specific usage restrictions. Please refer to the original model documentation for licensing details.