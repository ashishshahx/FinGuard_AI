"""
Metrics Module

This module contains evaluation metrics for the FinGuard AI
fraud detection platform.

Main metrics:
1. Accuracy
2. Precision
3. Recall
4. F1 Score
5. ROC-AUC
6. Confusion Matrix
7. Classification Report

Project:
FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform
"""

from typing import Dict, Optional

import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)


class FraudMetrics:
    """
    Calculate and organize fraud detection metrics.

    Parameters
    ----------
    y_true : array-like
        Actual labels.

    y_pred : array-like
        Predicted labels.

    y_prob : array-like, optional
        Probability of the fraud class (class 1).
    """

    def __init__(
        self,
        y_true,
        y_pred,
        y_prob: Optional[np.ndarray] = None,
    ):
        self.y_true = np.asarray(y_true)
        self.y_pred = np.asarray(y_pred)

        if y_prob is not None:
            self.y_prob = np.asarray(y_prob)
        else:
            self.y_prob = None

        self._validate_inputs()

    # ========================================================
    # 1. Validate Inputs
    # ========================================================

    def _validate_inputs(self):
        """Validate prediction and label arrays."""

        if len(self.y_true) != len(self.y_pred):
            raise ValueError(
                "y_true and y_pred must have "
                "the same length."
            )

        if self.y_true.ndim != 1:
            raise ValueError(
                "y_true must be a 1-dimensional array."
            )

        if self.y_pred.ndim != 1:
            raise ValueError(
                "y_pred must be a 1-dimensional array."
            )

        if self.y_prob is not None:

            if len(self.y_prob) != len(self.y_true):
                raise ValueError(
                    "y_prob and y_true must have "
                    "the same length."
                )

            if np.any(self.y_prob < 0) or np.any(
                self.y_prob > 1
            ):
                raise ValueError(
                    "y_prob values must be between 0 and 1."
                )

    # ========================================================
    # 2. Accuracy
    # ========================================================

    def accuracy(self) -> float:
        """
        Calculate accuracy.

        Accuracy =
        Correct Predictions / Total Predictions
        """

        return accuracy_score(
            self.y_true,
            self.y_pred,
        )

    # ========================================================
    # 3. Precision
    # ========================================================

    def precision(self) -> float:
        """
        Calculate precision for fraud class.

        Precision =
        TP / (TP + FP)
        """

        return precision_score(
            self.y_true,
            self.y_pred,
            pos_label=1,
            zero_division=0,
        )

    # ========================================================
    # 4. Recall
    # ========================================================

    def recall(self) -> float:
        """
        Calculate recall for fraud class.

        Recall =
        TP / (TP + FN)
        """

        return recall_score(
            self.y_true,
            self.y_pred,
            pos_label=1,
            zero_division=0,
        )

    # ========================================================
    # 5. F1 Score
    # ========================================================

    def f1(self) -> float:
        """
        Calculate F1 score for fraud class.

        F1 =
        2 * Precision * Recall
        ----------------------
        Precision + Recall
        """

        return f1_score(
            self.y_true,
            self.y_pred,
            pos_label=1,
            zero_division=0,
        )

    # ========================================================
    # 6. ROC-AUC
    # ========================================================

    def roc_auc(self) -> Optional[float]:
        """
        Calculate ROC-AUC using fraud probability.

        Returns None if probability scores are unavailable
        or only one class exists in y_true.
        """

        if self.y_prob is None:
            return None

        if len(np.unique(self.y_true)) < 2:
            return None

        return roc_auc_score(
            self.y_true,
            self.y_prob,
        )

    # ========================================================
    # 7. Confusion Matrix
    # ========================================================

    def confusion_matrix(self) -> np.ndarray:
        """
        Calculate confusion matrix.

        Matrix format:

                    Predicted
                  0         1
        Actual
        0        TN        FP
        1        FN        TP
        """

        return confusion_matrix(
            self.y_true,
            self.y_pred,
            labels=[0, 1],
        )

    # ========================================================
    # 8. Extract TN, FP, FN, TP
    # ========================================================

    def confusion_values(self) -> Dict[str, int]:
        """
        Return TN, FP, FN and TP separately.
        """

        cm = self.confusion_matrix()

        tn, fp, fn, tp = cm.ravel()

        return {
            "TN": int(tn),
            "FP": int(fp),
            "FN": int(fn),
            "TP": int(tp),
        }

    # ========================================================
    # 9. Classification Report
    # ========================================================

    def classification_report(
        self,
        output_dict: bool = False,
    ):
        """
        Generate classification report.
        """

        return classification_report(
            self.y_true,
            self.y_pred,
            labels=[0, 1],
            target_names=[
                "Non-Fraud",
                "Fraud",
            ],
            zero_division=0,
            output_dict=output_dict,
        )

    # ========================================================
    # 10. All Metrics
    # ========================================================

    def calculate_all(self) -> Dict[str, Optional[float]]:
        """
        Calculate all major evaluation metrics.
        """

        return {
            "accuracy": self.accuracy(),
            "precision": self.precision(),
            "recall": self.recall(),
            "f1_score": self.f1(),
            "roc_auc": self.roc_auc(),
        }

    # ========================================================
    # 11. Percentage Metrics
    # ========================================================

    def calculate_percentages(
        self,
    ) -> Dict[str, Optional[float]]:
        """
        Return Accuracy, Precision, Recall and F1
        as percentages.
        """

        metrics = self.calculate_all()

        return {
            key: (
                value * 100
                if value is not None
                else None
            )
            for key, value in metrics.items()
        }

    # ========================================================
    # 12. Metrics DataFrame
    # ========================================================

    def to_dataframe(self) -> pd.DataFrame:
        """
        Convert metrics into a pandas DataFrame.
        """

        metrics = self.calculate_all()

        df = pd.DataFrame(
            {
                "Metric": [
                    "Accuracy",
                    "Precision",
                    "Recall",
                    "F1 Score",
                    "ROC-AUC",
                ],
                "Score": [
                    metrics["accuracy"],
                    metrics["precision"],
                    metrics["recall"],
                    metrics["f1_score"],
                    metrics["roc_auc"],
                ],
            }
        )

        return df

    # ========================================================
    # 13. Print Results
    # ========================================================

    def print_results(self):
        """
        Print complete evaluation results.
        """

        metrics = self.calculate_all()
        confusion = self.confusion_values()

        print("=" * 60)
        print("FRAUD DETECTION MODEL EVALUATION")
        print("=" * 60)

        print(
            f"Accuracy  : "
            f"{metrics['accuracy']:.4f}"
        )

        print(
            f"Precision : "
            f"{metrics['precision']:.4f}"
        )

        print(
            f"Recall    : "
            f"{metrics['recall']:.4f}"
        )

        print(
            f"F1 Score  : "
            f"{metrics['f1_score']:.4f}"
        )

        if metrics["roc_auc"] is not None:
            print(
                f"ROC-AUC   : "
                f"{metrics['roc_auc']:.4f}"
            )
        else:
            print("ROC-AUC   : N/A")

        print("-" * 60)

        print(
            f"True Negative  (TN): "
            f"{confusion['TN']}"
        )

        print(
            f"False Positive (FP): "
            f"{confusion['FP']}"
        )

        print(
            f"False Negative (FN): "
            f"{confusion['FN']}"
        )

        print(
            f"True Positive  (TP): "
            f"{confusion['TP']}"
        )

        print("=" * 60)


# ============================================================
# Helper Functions
# ============================================================

def calculate_metrics(
    y_true,
    y_pred,
    y_prob=None,
) -> Dict[str, Optional[float]]:
    """
    Simple helper function to calculate all metrics.

    This is useful when a class object is not required.
    """

    evaluator = FraudMetrics(
        y_true=y_true,
        y_pred=y_pred,
        y_prob=y_prob,
    )

    return evaluator.calculate_all()


def print_metrics(
    y_true,
    y_pred,
    y_prob=None,
):
    """
    Simple helper function to print metrics.
    """

    evaluator = FraudMetrics(
        y_true=y_true,
        y_pred=y_pred,
        y_prob=y_prob,
    )

    evaluator.print_results()


# ============================================================
# Test
# ============================================================

def main():

    print("Testing FraudMetrics...")

    # Actual labels
    y_true = np.array([
        0,
        0,
        1,
        1,
        0,
        1,
        0,
        1,
        1,
        0,
    ])

    # Predicted labels
    y_pred = np.array([
        0,
        0,
        1,
        0,
        0,
        1,
        0,
        1,
        1,
        1,
    ])

    # Probability of fraud class
    y_prob = np.array([
        0.10,
        0.20,
        0.90,
        0.40,
        0.15,
        0.85,
        0.25,
        0.80,
        0.95,
        0.70,
    ])

    evaluator = FraudMetrics(
        y_true=y_true,
        y_pred=y_pred,
        y_prob=y_prob,
    )

    # Print all results
    evaluator.print_results()

    # Dictionary
    print("\nMetrics Dictionary:")
    print(evaluator.calculate_all())

    # Confusion values
    print("\nConfusion Matrix Values:")
    print(evaluator.confusion_values())

    # Classification report
    print("\nClassification Report:")
    print(
        evaluator.classification_report()
    )

    # DataFrame
    print("\nMetrics DataFrame:")
    print(
        evaluator.to_dataframe()
    )

    print(
        "\nFraudMetrics test completed."
    )


if __name__ == "__main__":
    main()