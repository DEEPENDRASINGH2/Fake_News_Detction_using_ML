📰 Fake News Detection Web Application

A Machine Learning–based web application that detects whether a given news article is Fake or Real using Natural Language Processing (NLP) and presents results through an interactive Flask web interface.

🚀 Features
🔍 Fake vs Real news classification
🤖 Machine Learning & NLP-based model
🌐 Flask-powered web application
🎤 Multilingual Text-to-Speech (English, Hindi, Japanese, etc.)
✨ Word-by-word voice highlighting while reading
🎨 Modern UI with background image and glassmorphism design
🧠 Trained model and vectorizer saved using .pkl files

🛠️ Technologies Used
Python
Machine Learning
Natural Language Processing (NLP)
Flask
HTML, CSS, JavaScript
SpeechSynthesis API (Browser-based TTS)
Scikit-learn
Pandas, NumPy

📂 Project Structure
FakeNewsApp/
│
├── app.py
├── model/
│   ├── fake_news_model.pkl
│   └── vectorizer.pkl
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   ├── script.js
│   └── images/
│       └── wp3396924.jpg
│
├── data/
│   ├── Fake.csv
│   └── True.csv
│
└── requirements.txt

⚙️ How It Works

User enters or pastes news text into the web interface
Text is transformed using a trained vectorizer
The Machine Learning model predicts whether the news is Fake or Real
Result is displayed on the UI
User can listen to the news in multiple languages using Text-to-Speech

▶️ How to Run the Project
1️⃣ Clone the repository
git clone https://github.com/your-username/Fake-News-Detection.git
cd Fake-News-Detection
2️⃣ Install dependencies
pip install -r requirements.txt
3️⃣ Run the Flask app
python app.py
4️⃣ Open in browser
http://127.0.0.1:5000/

📊 Model Performance
Accuracy: ~98%
Trained on combined Fake and True news datasets
Uses NLP techniques such as text vectorization

🎯 Future Improvements
🌍 Auto language detection and translation
📈 Confidence score visualization
👤 User login and history tracking
☁️ Cloud deployment (Render / Railway)
🧠 Explainable AI (why news is fake or real)

👨‍💻 Author

Deependra Singh
Machine Learning Enthusiast | Python Developer

📌 Feel free to fork, star ⭐, or contribute to this project!
