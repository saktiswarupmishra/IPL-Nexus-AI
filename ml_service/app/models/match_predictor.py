"""
Match Winner Prediction Model.

Trains XGBoost and RandomForest classifiers, compares via cross-validation,
and persists the best model.  Provides rule-based heuristic fallback when
no trained model is available.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from app.config import settings, SAVED_MODELS_DIR

logger = logging.getLogger(__name__)

# ── Module-level state ──────────────────────────────────────────────────────
_model: XGBClassifier | RandomForestClassifier | None = None
_scaler: StandardScaler | None = None
_feature_columns: list[str] | None = None

# Columns to exclude from the feature matrix
_META_COLUMNS = {"team1_wins", "match_id"}


# ─────────────────────────────────────────────────────────────────────────────
# Training
# ─────────────────────────────────────────────────────────────────────────────

def train_model(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """
    Train XGBoost & RandomForest, compare with stratified CV, persist the
    best model and return a metrics summary.

    Parameters
    ----------
    df : pd.DataFrame
        Output of ``build_training_dataset`` – must include *team1_wins*.

    Returns
    -------
    dict with keys: best_model, accuracy, f1, auc, cv_scores, feature_importance
    """
    global _model, _scaler, _feature_columns

    if df.empty or "team1_wins" not in df.columns:
        raise ValueError("Training dataframe is empty or missing target column")

    feature_cols = [c for c in df.columns if c not in _META_COLUMNS]
    _feature_columns = feature_cols

    X = df[feature_cols].values.astype(np.float32)
    y = df["team1_wins"].values.astype(np.int32)

    # Scale features
    _scaler = StandardScaler()
    X_scaled = _scaler.fit_transform(X)

    # ── Candidate models ────────────────────────────────────────────────────
    skf = StratifiedKFold(n_splits=settings.CV_FOLDS, shuffle=True, random_state=settings.RANDOM_STATE)

    xgb = XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=settings.RANDOM_STATE,
    )

    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        random_state=settings.RANDOM_STATE,
    )

    xgb_scores = cross_val_score(xgb, X_scaled, y, cv=skf, scoring="accuracy")
    rf_scores = cross_val_score(rf, X_scaled, y, cv=skf, scoring="accuracy")

    logger.info("XGBoost CV accuracy: %.4f ± %.4f", xgb_scores.mean(), xgb_scores.std())
    logger.info("RandomForest CV accuracy: %.4f ± %.4f", rf_scores.mean(), rf_scores.std())

    # Pick the better performer
    if xgb_scores.mean() >= rf_scores.mean():
        best_name = "XGBoost"
        best_estimator = xgb
        best_cv = xgb_scores
    else:
        best_name = "RandomForest"
        best_estimator = rf
        best_cv = rf_scores

    # Final fit on full dataset
    best_estimator.fit(X_scaled, y)
    _model = best_estimator

    y_pred = best_estimator.predict(X_scaled)
    y_proba = best_estimator.predict_proba(X_scaled)[:, 1]

    acc = accuracy_score(y, y_pred)
    f1 = f1_score(y, y_pred)
    auc = roc_auc_score(y, y_proba)

    logger.info("Final model (%s) – Accuracy: %.4f | F1: %.4f | AUC: %.4f", best_name, acc, f1, auc)
    logger.info("\n%s", classification_report(y, y_pred, target_names=["team2_wins", "team1_wins"]))

    # ── Persist artifacts ───────────────────────────────────────────────────
    SAVED_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_estimator, settings.MATCH_PREDICTOR_PATH)
    joblib.dump(_feature_columns, settings.FEATURE_COLUMNS_PATH)
    joblib.dump(_scaler, settings.SCALER_PATH)
    logger.info("Model artifacts saved to %s", SAVED_MODELS_DIR)

    return {
        "best_model": best_name,
        "accuracy": round(acc, 4),
        "f1": round(f1, 4),
        "auc": round(auc, 4),
        "cv_scores": best_cv.tolist(),
        "cv_mean": round(best_cv.mean(), 4),
        "cv_std": round(best_cv.std(), 4),
        "feature_importance": get_feature_importance(),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Prediction
# ─────────────────────────────────────────────────────────────────────────────

def load_model() -> bool:
    """Load persisted model artifacts. Returns True on success."""
    global _model, _scaler, _feature_columns
    try:
        _model = joblib.load(settings.MATCH_PREDICTOR_PATH)
        _feature_columns = joblib.load(settings.FEATURE_COLUMNS_PATH)
        _scaler = joblib.load(settings.SCALER_PATH)
        logger.info("Loaded trained model from %s", settings.MATCH_PREDICTOR_PATH)
        return True
    except FileNotFoundError:
        logger.warning("No trained model found – heuristic fallback will be used")
        return False
    except Exception as exc:
        logger.error("Error loading model: %s", exc)
        return False


def predict_winner(features: dict[str, Any]) -> dict[str, Any]:
    """
    Predict match winner.

    When a trained model is loaded, uses it for inference.
    Otherwise falls back to a transparent heuristic based on the features.
    """
    if _model is not None and _feature_columns is not None and _scaler is not None:
        return _predict_with_model(features)
    return _predict_heuristic(features)


def _predict_with_model(features: dict[str, Any]) -> dict[str, Any]:
    """Model-based prediction."""
    vec = np.array(
        [features.get(c, 0.0) for c in _feature_columns], dtype=np.float32
    ).reshape(1, -1)
    vec_scaled = _scaler.transform(vec)

    proba = _model.predict_proba(vec_scaled)[0]
    pred_class = int(_model.predict(vec_scaled)[0])

    return {
        "prediction": "team1" if pred_class == 1 else "team2",
        "team1_win_probability": round(float(proba[1]), 4),
        "team2_win_probability": round(float(proba[0]), 4),
        "confidence": round(float(max(proba)), 4),
        "method": "ml_model",
        "feature_importance": get_feature_importance(),
    }


def _predict_heuristic(features: dict[str, Any]) -> dict[str, Any]:
    """
    Rule-based fallback when no trained model is available.
    Weighted combination of key signal features.
    """
    weights = {
        "win_rate_diff": 0.25,
        "team1_h2h_win_rate": 0.15,
        "form_diff": 0.20,
        "team1_venue_win_rate": 0.10,
        "batting_diff": 0.10,
        "bowling_diff": 0.05,
        "toss_winner_is_team1": 0.05,
        "team1_home_away_diff": 0.10,
    }

    score = 0.5  # neutral baseline
    for feat, w in weights.items():
        val = features.get(feat, 0.0)
        # Normalise h2h and venue win rates around 0.5
        if feat in ("team1_h2h_win_rate", "team1_venue_win_rate"):
            val = val - 0.5
        score += w * val

    # Clamp to [0.05, 0.95]
    team1_prob = float(np.clip(score, 0.05, 0.95))
    team2_prob = round(1.0 - team1_prob, 4)
    team1_prob = round(team1_prob, 4)

    return {
        "prediction": "team1" if team1_prob >= 0.5 else "team2",
        "team1_win_probability": team1_prob,
        "team2_win_probability": team2_prob,
        "confidence": round(max(team1_prob, team2_prob), 4),
        "method": "heuristic",
        "feature_importance": {
            feat: round(w, 4) for feat, w in sorted(weights.items(), key=lambda x: -x[1])
        },
    }


# ─────────────────────────────────────────────────────────────────────────────
# Feature importance (SHAP-style via model internals)
# ─────────────────────────────────────────────────────────────────────────────

def get_feature_importance() -> dict[str, float]:
    """
    Return feature importance dict from the trained model.
    Uses ``feature_importances_`` (gain-based for XGB, Gini for RF).
    """
    if _model is None or _feature_columns is None:
        return {}
    importances = _model.feature_importances_
    pairs = sorted(
        zip(_feature_columns, importances),
        key=lambda x: -x[1],
    )
    return {name: round(float(imp), 6) for name, imp in pairs}


def is_model_loaded() -> bool:
    """Check if a trained model is currently loaded."""
    return _model is not None
