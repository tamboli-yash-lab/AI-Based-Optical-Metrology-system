"""
ML ENGINE (HYBRID ADVANCED AI)
-----------------------------
- Isolation Forest (unsupervised anomaly detection)
- Neural Network (MLP) for pattern learning
- Feature engineering included
- Ensemble decision making
"""

import pandas as pd
import numpy as np
import joblib

from sklearn.ensemble import IsolationForest
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

MODEL_PATH = "hybrid_model.pkl"


class MLEngine:
    def __init__(self):
        self.scaler = StandardScaler()

        self.iso_model = IsolationForest(
            contamination=0.05,
            random_state=42
        )

        self.nn_model = MLPClassifier(
            hidden_layer_sizes=(64, 32),
            activation='relu',
            max_iter=500
        )

        self.trained = False

    # =========================
    # FEATURE ENGINEERING
    # =========================
    def create_features(self, df):
        df = df.copy()

        df['temp_humidity_ratio'] = df['temp'] / (df['humidity'] + 1)
        df['pressure_temp_ratio'] = df['pressure'] / (df['temp'] + 1)

        df['temp_mean'] = df['temp'].rolling(5).mean()
        df['humidity_mean'] = df['humidity'].rolling(5).mean()

        # 🔥 FIX NaN VALUES
        df = df.ffill().bfill()
        df = df.fillna(0)

        return df

    # =========================
    # TRAIN MODEL
    # =========================
    def train(self, df):
        df = self.create_features(df)

        features = [
            'temp', 'humidity', 'pressure', 'ri',
            'temp_humidity_ratio', 'pressure_temp_ratio',
            'temp_mean', 'humidity_mean'
        ]

        X = df[features]

        # 🔥 FIX NaN + INF
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.fillna(0)

        # 🔥 RESTORE SCALING (YOU MISSED THIS)
        X_scaled = self.scaler.fit_transform(X)

        # Train Isolation Forest
        self.iso_model.fit(X_scaled)

        # Generate pseudo labels
        iso_preds = self.iso_model.predict(X_scaled)
        y = np.where(iso_preds == -1, 1, 0)

        # Train Neural Network
        self.nn_model.fit(X_scaled, y)

        # Save model
        joblib.dump((self.iso_model, self.nn_model, self.scaler), MODEL_PATH)

        self.trained = True
        print("✅ Model trained and saved")

    # =========================
    # LOAD MODEL
    # =========================
    def load(self):
        self.iso_model, self.nn_model, self.scaler = joblib.load(MODEL_PATH)
        self.trained = True
        print("✅ Model loaded")

    # =========================
    # PREDICT
    # =========================
    def predict(self, df):
        if not self.trained:
            self.load()

        df = self.create_features(df)

        features = [
            'temp', 'humidity', 'pressure', 'ri',
            'temp_humidity_ratio', 'pressure_temp_ratio',
            'temp_mean', 'humidity_mean'
        ]

        X = df[features]

        # 🔥 FIX NaN + INF
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.fillna(0)

        # 🔥 APPLY SAME SCALER
        X_scaled = self.scaler.transform(X)

        iso_preds = self.iso_model.predict(X_scaled)
        iso_preds = np.where(iso_preds == -1, 1, 0)

        nn_preds = self.nn_model.predict(X_scaled)

        # Ensemble logic
        rule_based = ((df['temp'] > 38) | (df['humidity'] < 25)).astype(int)
        ml_based = ((iso_preds + nn_preds) >= 1).astype(int)

        final = (ml_based + rule_based) >= 1

        df['anomaly'] = final.astype(int)
        df['iso_flag'] = iso_preds
        df['nn_flag'] = nn_preds

        df['score'] = self.iso_model.decision_function(X_scaled)

        return df

    # =========================
    # REAL-TIME DETECTION
    # =========================
    def detect_latest(self, df):
        df = self.predict(df.tail(1))
        return df[['anomaly', 'score']].iloc[0].to_dict()