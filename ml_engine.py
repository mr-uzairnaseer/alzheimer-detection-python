import os
import io
import numpy as np
from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from transformers import pipeline

# We use a real pre-trained Vision Transformer model for Alzheimer's classification from HuggingFace
classifier = None

def load_model_if_needed():
    global classifier
    if classifier is None:
        try:
            print("Loading pre-trained Alzheimer's model from HuggingFace...")
            classifier = pipeline("image-classification", model="Falah/Alzheimer_classification_model")
            print("Model loaded successfully!")
        except Exception as e:
            print(f"Error loading model: {e}")

def predict(image_path):
    load_model_if_needed()
    if classifier is None:
        return "Model not loaded", 0.0
    
    try:
        # The pipeline accepts a PIL Image directly
        image = Image.open(image_path).convert('RGB')
        results = classifier(image)
        
        # results is a list of dicts like [{'score': 0.9, 'label': 'Non_Demented'}, ...]
        # We take the top prediction
        top_result = results[0]
        predicted_label = top_result['label'].replace('_', ' ')
        confidence = float(top_result['score'])
        return predicted_label, confidence
    except Exception as e:
        print(f"Error during prediction: {e}")
        return "Prediction Error", 0.0

def generate_pdf_report(prediction_record, image_path):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 80, "Alzheimer Disease Detection Report")
    
    # Patient / User Info
    c.setFont("Helvetica", 14)
    c.drawString(50, height - 130, f"User ID: {prediction_record.user_id}")
    c.drawString(50, height - 150, f"Report Date: {prediction_record.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
    c.drawString(50, height - 170, f"Image ID: {prediction_record.image_filename}")
    
    # Prediction Results
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 220, "Prediction Results:")
    c.setFont("Helvetica", 14)
    c.drawString(50, height - 250, f"Diagnosis: {prediction_record.predicted_class}")
    c.drawString(50, height - 270, f"Confidence Score: {prediction_record.confidence * 100:.2f}%")
    
    # Draw Image
    try:
        if os.path.exists(image_path):
            img = ImageReader(image_path)
            c.drawImage(img, 50, height - 600, width=300, preserveAspectRatio=True)
    except Exception as e:
        print(f"Could not add image to PDF: {e}")
        c.drawString(50, height - 320, "[Image could not be loaded]")
        
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer
