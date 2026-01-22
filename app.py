from flask import Flask, render_template, request
import pickle
import re

app = Flask(__name__, template_folder="templates", static_folder="static")

model = pickle.load(open("model/fake_news_model.pkl", "rb"))
vectorizer = pickle.load(open("model/vectorizer.pkl", "rb"))

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z ]', '', text)
    return text

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/predict', methods=['POST'])
def predict():
    news = request.form['news']

    cleaned = clean_text(news)
    vect = vectorizer.transform([cleaned])
    pred = model.predict(vect)

    result = "FAKE NEWS" if pred[0] == 1 else "REAL NEWS"

    return render_template("index.html", prediction=result, news=news)

if __name__ == "__main__":
    app.run(debug=True)
