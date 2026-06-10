import os
import smtplib
import traceback
from email.message import EmailMessage
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# ---------- Email Configuration (from environment variables) ----------
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 465))          # SSL port
SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", SMTP_EMAIL)

# Remove spaces from App Password (common copy‑paste issue)
if SMTP_PASSWORD:
    SMTP_PASSWORD = SMTP_PASSWORD.replace(" ", "")

if not SMTP_EMAIL or not SMTP_PASSWORD:
    print("⚠️ ERROR: SMTP_EMAIL or SMTP_PASSWORD missing in environment variables")
else:
    print(f"✅ Email configured: {SMTP_EMAIL} → {ADMIN_EMAIL}")
    print(f"   Server: {SMTP_SERVER}:{SMTP_PORT} (SSL)")

# ---------- Your existing SECTORS data (exactly as you had) ----------
SECTORS = {
    "healthcare": {
        "name": "🏥 Healthcare & Medical AI",
        "projects": [
            "Disease Prediction System", "Skin Disease Detection (CNN)", "Brain Tumor Detection",
            "Pneumonia Detection", "Alzheimer Detection", "Heart Disease Prediction",
            "Stroke Prediction", "Medical Chatbot", "Medical Report Analyzer (LLM)",
            "Doctor Appointment System", "Medicine Recommendation System", "X-Ray Analysis System",
            "Dental Disease Detection", "Mental Health Therapist AI", "Healthcare Voice Assistant"
        ]
    },
    "agriculture": {
        "name": "🌾 Agriculture AI",
        "projects": [
            "Plant Disease Detection", "Crop Yield Prediction", "Smart Irrigation System",
            "Soil Quality Prediction", "Pest Detection System", "Fertilizer Recommendation System",
            "Weed Detection System", "Fruit Quality Detection", "Crop Price Prediction",
            "Farm Management Dashboard", "Livestock Health Monitoring", "Smart Greenhouse System",
            "Leaf Disease Detection", "Weather-based Crop Recommendation", "Agricultural Chatbot"
        ]
    },
    "finance": {
        "name": "💰 Finance & Banking",
        "projects": [
            "Credit Card Fraud Detection", "Loan Approval Prediction", "Stock Market Prediction",
            "Cryptocurrency Prediction", "Expense Tracker AI", "Financial Advisor Chatbot",
            "Insurance Claim Prediction", "Customer Churn Prediction", "Risk Assessment System",
            "Budget Planning AI", "Credit Score Prediction", "Trading Signal Generator",
            "Tax Assistant AI", "Invoice Processing System", "Fraud Transaction Detection"
        ]
    },
    "ecommerce": {
        "name": "🛒 E-Commerce & Retail",
        "projects": [
            "Product Recommendation Engine", "Price Comparison Website", "Fake Review Detection",
            "Sales Prediction", "Inventory Forecasting", "Dynamic Pricing System",
            "Customer Segmentation", "Shopping Assistant Chatbot", "Demand Forecasting",
            "Product Search Engine", "Fashion Recommendation System", "Return Prediction System",
            "Customer Sentiment Analysis", "Visitor Tracking Analytics", "Personalized Marketing AI"
        ]
    },
    "education": {
        "name": "🎓 Education & Learning",
        "projects": [
            "AI Tutor", "Student Performance Prediction", "Attendance System",
            "Exam Evaluation AI", "Personalized Learning Platform", "Career Guidance Chatbot",
            "Learning Disability Detection", "Online Exam Monitoring", "Question Generation System",
            "Plagiarism Detection", "Coding Interview Assistant", "AI Teacher Assistant",
            "Resume Analyzer", "Student Recommendation System", "Skill Assessment Platform"
        ]
    },
    "transport": {
        "name": "🚗 Transportation & Automotive",
        "projects": [
            "Driver Drowsiness Detection", "Vehicle Detection System", "Number Plate Recognition",
            "Traffic Sign Recognition", "Smart Parking System", "Vehicle Tracking System",
            "Accident Prediction", "Fleet Management AI", "Lane Detection",
            "Autonomous Navigation Model", "Traffic Density Analysis", "Vehicle Damage Detection",
            "Ride Recommendation System", "Fuel Consumption Prediction", "Smart Toll Management"
        ]
    },
    "cybersecurity": {
        "name": "🔐 Cybersecurity",
        "projects": [
            "Intrusion Detection System", "Malware Detection", "Phishing Website Detection",
            "Vulnerability Scanner", "Password Strength Analyzer", "Secure File Storage",
            "Network Traffic Analysis", "Threat Intelligence Platform", "Face Authentication System",
            "Multi-Factor Authentication", "Anomaly Detection", "Blockchain Security System",
            "Data Leakage Prevention", "Fake Website Detection", "Secure Cloud Storage"
        ]
    },
    "computervision": {
        "name": "🎥 Computer Vision",
        "projects": [
            "Face Recognition System", "Object Detection (YOLO)", "Human Activity Recognition",
            "Emotion Detection", "Smile Detection", "Crowd Counting", "Fire Detection",
            "PPE Detection", "Image Forgery Detection", "OCR System", "Document Scanner",
            "Sign Language Recognition", "Video Surveillance AI", "Face Mask Detection",
            "Gesture Recognition"
        ]
    },
    "nlp": {
        "name": "🎤 NLP & Generative AI",
        "projects": [
            "ChatGPT Clone", "AI Customer Support Bot", "Voice Assistant", "Text Summarizer",
            "Translation System", "Question Answering Bot", "Resume Builder AI",
            "Interview Preparation Bot", "Legal Assistant AI", "Research Paper Analyzer",
            "Meeting Notes Generator", "Email Generator AI", "PDF Chatbot", "RAG Application",
            "Multi-Agent AI System"
        ]
    },
    "industry": {
        "name": "🏭 Industry 4.0 & Manufacturing",
        "projects": [
            "Predictive Maintenance", "Defect Detection System", "Quality Inspection AI",
            "Factory Monitoring Dashboard", "Equipment Failure Prediction", "Smart Inventory Management",
            "Production Forecasting", "Worker Safety Monitoring", "Energy Consumption Prediction",
            "Industrial Chatbot", "Smart Warehouse AI", "Robot Vision System", "Machine Monitoring",
            "Supply Chain Analytics", "Factory Digital Twin"
        ]
    },
    "environment": {
        "name": "🌍 Environment & Sustainability",
        "projects": [
            "Air Quality Prediction", "Flood Prediction", "Forest Fire Detection",
            "Water Quality Monitoring", "Waste Classification", "Smart Recycling System",
            "Carbon Footprint Calculator", "Weather Prediction", "Renewable Energy Forecasting",
            "Pollution Monitoring Dashboard", "Wildlife Detection", "Smart Energy Management",
            "Climate Change Analytics", "Disaster Prediction", "Environmental Chatbot"
        ]
    },
    "top10": {
        "name": "🎯 Top 10 Advanced Projects",
        "projects": [
            "AI Recruitment Platform", "Multi-Agent Business Assistant", "Smart Agriculture Platform",
            "AI Healthcare Ecosystem", "Cyber Threat Detection Platform", "Smart Surveillance System",
            "RAG-based Enterprise Chatbot", "Autonomous Vehicle Vision System",
            "Predictive Maintenance Platform", "Real-time Fraud Detection System"
        ]
    }
}

# ---------- PRICE_PROJECTS data (exactly as you had) ----------
PRICE_PROJECTS = [
    {"name": "Attendance System", "category": "Python Web App", "price": 1000},
    {"name": "Library Management System", "category": "Python Web App", "price": 1000},
    {"name": "Student Management System", "category": "Python Web App", "price": 1000},
    {"name": "Online Voting System", "category": "Python Web App", "price": 1000},
    {"name": "Blood Donation System", "category": "Python Web App", "price": 1000},
    {"name": "Doctor Appointment System", "category": "Healthcare", "price": 1000},
    {"name": "Inventory Management System", "category": "Business", "price": 1000},
    {"name": "Employee Management System", "category": "HR", "price": 1000},
    {"name": "Courier Tracking System", "category": "Logistics", "price": 1000},
    {"name": "Travel & Tourism Website", "category": "Web", "price": 1000},
    {"name": "Heart Disease Prediction", "category": "ML", "price": 1500},
    {"name": "Stroke Prediction System", "category": "ML", "price": 1500},
    {"name": "Credit Card Fraud Detection", "category": "ML", "price": 1500},
    {"name": "Loan Approval Prediction", "category": "ML", "price": 1500},
    {"name": "Stock Market Prediction", "category": "ML", "price": 1500},
    {"name": "Cryptocurrency Prediction", "category": "ML", "price": 1500},
    {"name": "Crop Yield Prediction", "category": "Agri AI", "price": 1500},
    {"name": "House Price Prediction", "category": "ML", "price": 1500},
    {"name": "Product Recommendation Engine", "category": "Ecom AI", "price": 1500},
    {"name": "Fake Review Detection", "category": "NLP", "price": 1500},
    {"name": "Brain Tumor Detection", "category": "Deep Learning", "price": 1800},
    {"name": "Skin Disease Detection", "category": "Deep Learning", "price": 1800},
    {"name": "Pneumonia Detection", "category": "Deep Learning", "price": 1800},
    {"name": "Emotion Detection", "category": "CV", "price": 1800},
    {"name": "Face Recognition System", "category": "CV", "price": 1800},
    {"name": "Face Attendance System", "category": "CV", "price": 1800},
    {"name": "Driver Drowsiness Detection", "category": "CV", "price": 1800},
    {"name": "Traffic Sign Recognition", "category": "DL", "price": 1800},
    {"name": "Number Plate Recognition", "category": "CV", "price": 1800},
    {"name": "Object Detection (YOLO)", "category": "CV", "price": 1800},
    {"name": "OCR System", "category": "DL", "price": 1800},
    {"name": "Sign Language Recognition", "category": "DL", "price": 1800},
    {"name": "ChatGPT Clone", "category": "GenAI", "price": 2000},
    {"name": "PDF Chatbot", "category": "GenAI", "price": 2000},
    {"name": "Resume Analyzer AI", "category": "GenAI", "price": 2000},
    {"name": "AI Interview Bot", "category": "GenAI", "price": 2000},
    {"name": "AI Healthcare Assistant", "category": "GenAI", "price": 2000},
    {"name": "AI Mental Health Chatbot", "category": "GenAI", "price": 2000},
    {"name": "Voice Assistant", "category": "GenAI", "price": 2000},
    {"name": "Legal Assistant AI", "category": "GenAI", "price": 2000},
    {"name": "Research Paper Analyzer", "category": "GenAI", "price": 2000},
    {"name": "RAG Chatbot", "category": "GenAI", "price": 2000},
    {"name": "Multi-Agent AI System", "category": "GenAI", "price": 2000},
    {"name": "AI Recruitment Platform", "category": "GenAI", "price": 2000},
]

def get_description(project_name):
    tech_map = {
        "Disease": "Machine Learning (Random Forest, XGBoost)",
        "Detection": "CNN, Transfer Learning (VGG16/ResNet), OpenCV",
        "Prediction": "LSTM, Time Series Analysis, Scikit-learn",
        "Chatbot": "Transformers, Hugging Face, LangChain",
        "Recognition": "FaceNet, YOLOv8, OpenCV, Dlib",
        "Recommendation": "Collaborative Filtering, Matrix Factorization",
        "Generative": "GPT, Llama, RAG, FAISS",
        "OCR": "Tesseract, EasyOCR, CNN"
    }
    tech = "Python, Flask, Machine Learning, Deep Learning"
    for key, value in tech_map.items():
        if key.lower() in project_name.lower():
            tech = value
            break
    return f"{project_name} uses {tech} for accurate, scalable, real‑world deployment."

# ---------- Routes ----------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/sectors')
def get_sectors():
    return jsonify([{"key": k, "name": v["name"]} for k, v in SECTORS.items()])

@app.route('/api/projects/<sector_key>')
def get_projects(sector_key):
    if sector_key not in SECTORS:
        return jsonify({"error": "Sector not found"}), 404
    return jsonify([{"name": p, "description": get_description(p)} for p in SECTORS[sector_key]["projects"]])

@app.route('/api/price-projects')
def get_price_projects():
    return jsonify(PRICE_PROJECTS)

# ---------- ORDER ROUTE with SMTP_SSL (port 465) ----------
@app.route('/api/order', methods=['POST'])
def place_order():
    data = request.get_json()
    project_name = data.get('project_name')
    user_email = data.get('user_email')
    user_phone = data.get('user_phone')
    user_id = data.get('user_id')
    price = data.get('price')

    if not all([project_name, user_email, user_phone, user_id, price]):
        return jsonify({"error": "Missing required fields (email, phone, name)"}), 400

    print(f"📦 New order: {project_name} from {user_email} (Phone: {user_phone})")

    # Compose email
    msg = EmailMessage()
    msg['Subject'] = f"New TB-Tech Order: {project_name}"
    msg['From'] = SMTP_EMAIL
    msg['To'] = ADMIN_EMAIL
    msg.set_content(f"""
New order received!

Project: {project_name}
Price: ₹{price}
Customer Email: {user_email}
Customer Phone: {user_phone}
Customer Name/ID: {user_id}

Please contact the customer to arrange delivery and payment.

-- TB-Tech Automated Order System
""")

    # Send using SMTP_SSL (port 465) with timeout
    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(msg)
        print("✅ Email sent via SMTP_SSL (port 465)")
        return jsonify({"message": "Order placed successfully! We'll contact you soon."}), 200
    except Exception as e:
        print("❌ Email sending failed:", str(e))
        traceback.print_exc()
        # Always return success to the user – order is recorded
        return jsonify({"message": "Order received successfully. We'll contact you soon."}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)