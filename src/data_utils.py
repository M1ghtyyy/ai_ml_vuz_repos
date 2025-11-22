import pandas as pd
import numpy as np

DATE_FMT = None

def load_datasets(paths):
    dfs = [pd.read_csv(p) for p in paths]
    df = pd.concat(dfs, ignore_index=True)
    return df

def preprocess(df, fit_mode=True):
    df = df.copy()

    df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
    df['updated_at'] = pd.to_datetime(df['updated_at'], errors='coerce')

    if df['created_at'].dt.tz is not None:
        df['created_at'] = df['created_at'].dt.tz_localize(None)

    if df['updated_at'].dt.tz is not None:
        df['updated_at'] = df['updated_at'].dt.tz_localize(None)

    today = pd.Timestamp.now()

    df['age_days'] = (today - df['created_at']).dt.days.fillna(0).astype(int)
    df['days_since_update'] = (today - df['updated_at']).dt.days.fillna(0).astype(int)

    df['is_fork'] = df['fork'].astype(str).map({
        'True': 1, 'true': 1, 'False': 0, 'false': 0
    }).fillna(0).astype(int)

    df['is_archived'] = df['archived'].astype(str).map({
        'True': 1, 'true': 1, 'False': 0, 'false': 0
    }).fillna(0).astype(int)

    for c in [
        'size','stargazers_count','watchers_count',
        'forks_count','open_issues_count'
    ]:
        df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)

    df['stars_per_day'] = df['stargazers_count'] / df['age_days'].replace(0, 1)
    df['forks_to_stars'] = df['forks_count'] / df['stargazers_count'].replace(0, 1)

    df['owner_type'] = df['owner_type'].fillna('Unknown')
    ohe = pd.get_dummies(df['owner_type'], prefix='owner')
    df = pd.concat([df, ohe], axis=1)

    feature_cols = [
        'age_days','days_since_update','is_fork','is_archived',
        'size','stargazers_count','watchers_count',
        'forks_count','open_issues_count',
        'stars_per_day','forks_to_stars'
    ] + [c for c in df.columns if c.startswith('owner_')]

    X = df[feature_cols]
    X = X.select_dtypes(include=[np.number])

    y = None
    if 'score' in df.columns:
        y = pd.to_numeric(df['score'], errors='coerce').fillna(0)

    return X, y, df
