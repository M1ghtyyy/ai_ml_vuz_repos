import pandas as pd
import numpy as np
from catboost import CatBoostRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error

# -------------------------
#   TRAIN
# -------------------------

df = pd.read_csv("./datasets/personals/dataset_ivanov.csv")

# datetime
df["created_at"] = pd.to_datetime(df["created_at"])
df["updated_at"] = pd.to_datetime(df["updated_at"])
df["repo_age_days"] = (df["updated_at"] - df["created_at"]).dt.days
df["days_since_update"] = (pd.Timestamp.utcnow() - df["updated_at"]).dt.days
df["fork"] = df["fork"].astype(int)
df["archived"] = df["archived"].astype(int)

# Drop extra
df = df.drop(columns=["created_at", "updated_at", "fullname"], errors='ignore')

# Target & features
y = df["score"]
X = df.drop(columns=["score"])

# Categorical
cat_features = ["owner_type"]
cat_idx = [X.columns.get_loc(c) for c in cat_features if c in X.columns]

print(df["score"].describe())

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = CatBoostRegressor(
    iterations=500,
    learning_rate=0.05,
    depth=6,
    verbose=False
)
model.fit(X_train, y_train, cat_features=cat_idx)

# Feature importance
fi = model.get_feature_importance(prettified=True)
print(fi)

# Metrics
preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
rmse = np.sqrt(mean_squared_error(y_test, preds))

print("MAE:", mae)
print("RMSE:", rmse)

model.save_model("ai_repo_model.cbm")

print("-" * 40)
print("-" * 40)

# -------------------------
#   PREDICT ON NEW REPOS
# -------------------------

new_repo = pd.read_csv("./datasets/dataset.csv")

# Repeat SAME preprocessing
new_repo["created_at"] = pd.to_datetime(new_repo["created_at"])
new_repo["updated_at"] = pd.to_datetime(new_repo["updated_at"])
new_repo["repo_age_days"] = (new_repo["updated_at"] - new_repo["created_at"]).dt.days
new_repo["days_since_update"] = (pd.Timestamp.utcnow() - new_repo["updated_at"]).dt.days
new_repo["fork"] = new_repo["fork"].astype(int)
new_repo["archived"] = new_repo["archived"].astype(int)

# IMPORTANT: Drop same columns
new_repo = new_repo.drop(columns=["created_at", "updated_at", "fullname"], errors='ignore')

# -------------------------
#   ALIGN COLUMNS
# -------------------------

# 1. Add missing columns in new_repo
for col in X.columns:
    if col not in new_repo.columns:
        print(f"Adding missing column: {col}")
        new_repo[col] = 0

# 2. Remove extra columns not used by model
extra = [c for c in new_repo.columns if c not in X.columns]
if extra:
    print("Removing extra columns:", extra)
    new_repo = new_repo.drop(columns=extra)

# 3. Ensure identical ordering
new_repo = new_repo[X.columns]

# -------------------------
#   Predict
# -------------------------

prediction = model.predict(new_repo)
print(prediction)


print("Min prediction:", np.min(prediction))
print("Max prediction:", np.max(prediction))
print("Mean prediction:", np.mean(prediction))