import sys
import joblib
import pandas as pd
from github_fetch import extract_repo_info
from data_utils import preprocess

MODEL_PATH = "models/catboost_pipeline.joblib"

THRESHOLD = 50  # порог вредоносности

def predict_repo(url):

    print(f"[INFO] Fetching repo info: {url}")
    repo_features = extract_repo_info(url)

    df = pd.DataFrame([repo_features])

    X, _, df_full = preprocess(df)

    model = joblib.load(MODEL_PATH)

    score = model.predict(X)[0]

    label = "🔴 Вредоносный" if score > THRESHOLD else "🟢 Безопасный"

    print("\n===== РЕЗУЛЬТАТ =====")
    print(f"Repository: {url}")
    print(f"Malicious score: {score:.2f}")
    print(f"Classification: {label}")
    print("=====================\n")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python src/predict_repo.py <github_repo_url>")
        exit(1)

    repo_url = sys.argv[1]
    predict_repo(repo_url)
