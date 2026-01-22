import pandas as pd
import re
import pickle

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# ===============================
# 1. Load both datasets
# ===============================
fake_df = pd.read_csv("data/Fake.csv")
true_df = pd.read_csv("data/True.csv")

# Add labels
fake_df['label'] = 1   # Fake
true_df['label'] = 0   # Real

# Combine datasets
df = pd.concat([fake_df, true_df], axis=0)

print("Dataset Loaded:", df.shape)

# ===============================
# 2. Text column handling
# ===============================
# Kaggle fake-news dataset usually has 'text' column
df = df[['text', 'label']]

# ===============================
# 3. Cleaning
# ===============================
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-zA-Z ]', '', text)
    return text

df['text'] = df['text'].apply(clean_text)

# ===============================
# 4. Train-test split
# ===============================
X = df['text']
y = df['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ===============================
# 5. Vectorization
# ===============================
vectorizer = TfidfVectorizer(stop_words='english', max_df=0.7)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# ===============================
# 6. Model training
# ===============================
model = LogisticRegression(max_iter=1000)
model.fit(X_train_vec, y_train)

# ===============================
# 7. Evaluation
# ===============================
y_pred = model.predict(X_test_vec)
print("Accuracy:", accuracy_score(y_test, y_pred))

# ===============================
# 8. Save model
# ===============================
pickle.dump(model, open("model/fake_news_model.pkl", "wb"))
pickle.dump(vectorizer, open("model/vectorizer.pkl", "wb"))

print("✅ Model & Vectorizer saved successfully")
