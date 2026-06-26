"""
Training Script for IPL Match Prediction Model.

Connects to MongoDB, builds the feature-engineered dataset, trains and
compares models, logs metrics to MLflow, and saves the best model.

Usage:
    python -m app.train
"""

from __future__ import annotations

import asyncio
import logging
import sys
import time
from pathlib import Path

import mlflow
import motor.motor_asyncio as motor
import pandas as pd

from app.config import settings
from app.feature_engineering import build_training_dataset
from app.models.match_predictor import train_model

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger("ipl_ml_train")


async def run_training() -> None:
    """End-to-end training pipeline."""
    start = time.perf_counter()
    logger.info("=" * 70)
    logger.info("  IPL Intelligence Hub - ML Training Pipeline")
    logger.info("=" * 70)

    # ── 1. Connect to MongoDB ───────────────────────────────────────────────
    logger.info("Connecting to MongoDB at %s ...", settings.MONGODB_URI)
    client = motor.AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.MONGODB_DATABASE]

    # Quick connectivity check
    try:
        await db.command("ping")
        logger.info("[OK] MongoDB connection established")
    except Exception as exc:
        logger.error("[ERROR] Cannot reach MongoDB: %s", exc)
        sys.exit(1)

    # ── 2. Build dataset ────────────────────────────────────────────────────
    logger.info("Building training dataset...")
    df: pd.DataFrame = await build_training_dataset(db)

    if df.empty:
        logger.error("[ERROR] No training data found. Seed the matches collection first.")
        client.close()
        sys.exit(1)

    logger.info("Dataset shape: %d rows × %d columns", *df.shape)
    logger.info("Target distribution:\n%s", df["team1_wins"].value_counts().to_string())

    # ── 3. Train model ──────────────────────────────────────────────────────
    logger.info("Training models with %d-fold cross-validation...", settings.CV_FOLDS)

    # Try MLflow tracking – fall back to local-only if unavailable
    use_mlflow = False
    try:
        import socket
        from urllib.parse import urlparse
        url = urlparse(settings.MLFLOW_TRACKING_URI)
        host = url.hostname or "localhost"
        port = url.port or 5000
        
        # Test connection with a short 1.0s timeout
        with socket.create_connection((host, port), timeout=1.0):
            mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
            mlflow.set_experiment(settings.MLFLOW_EXPERIMENT_NAME)
            use_mlflow = True
            logger.info("MLflow tracking at %s", settings.MLFLOW_TRACKING_URI)
    except Exception:
        logger.warning("MLflow not reachable at %s – metrics will only be printed locally", settings.MLFLOW_TRACKING_URI)

    metrics = train_model(df)

    # ── 4. Log to MLflow ────────────────────────────────────────────────────
    if use_mlflow:
        try:
            with mlflow.start_run(run_name=f"ipl-{metrics['best_model'].lower()}"):
                mlflow.log_param("model_type", metrics["best_model"])
                mlflow.log_param("cv_folds", settings.CV_FOLDS)
                mlflow.log_param("n_samples", len(df))
                mlflow.log_param("n_features", len(df.columns) - 2)  # minus target + match_id

                mlflow.log_metric("accuracy", metrics["accuracy"])
                mlflow.log_metric("f1_score", metrics["f1"])
                mlflow.log_metric("auc_roc", metrics["auc"])
                mlflow.log_metric("cv_mean", metrics["cv_mean"])
                mlflow.log_metric("cv_std", metrics["cv_std"])

                # Log model artifacts
                mlflow.log_artifact(settings.MATCH_PREDICTOR_PATH)
                mlflow.log_artifact(settings.FEATURE_COLUMNS_PATH)
                mlflow.log_artifact(settings.SCALER_PATH)

            logger.info("[OK] Metrics and artifacts logged to MLflow")
        except Exception as exc:
            logger.warning("MLflow logging failed (non-fatal): %s", exc)

    # ── 5. Summary ──────────────────────────────────────────────────────────
    elapsed = time.perf_counter() - start
    logger.info("-" * 50)
    logger.info("  Best model     : %s", metrics["best_model"])
    logger.info("  Accuracy       : %.4f", metrics["accuracy"])
    logger.info("  F1 Score       : %.4f", metrics["f1"])
    logger.info("  AUC-ROC        : %.4f", metrics["auc"])
    logger.info("  CV Mean ± Std  : %.4f ± %.4f", metrics["cv_mean"], metrics["cv_std"])
    logger.info("  Training time  : %.1f s", elapsed)
    logger.info("-" * 50)

    top_features = sorted(
        metrics.get("feature_importance", {}).items(),
        key=lambda x: -x[1],
    )[:10]
    if top_features:
        logger.info("  Top-10 features:")
        for name, imp in top_features:
            logger.info("    %-30s  %.6f", name, imp)

    client.close()
    logger.info("[OK] Training complete - model saved to %s", settings.MATCH_PREDICTOR_PATH)


def main() -> None:
    asyncio.run(run_training())


if __name__ == "__main__":
    main()
