"""
===============================================================================
File Name   : cleaning.py
Project     : FinGuard AI
Author      : Abhay Raj Vishwakarma

Description:
    This module cleans the merged fraud detection dataset.

Responsibilities:
    1. Remove duplicate transactions
    2. Validate required columns
    3. Handle missing values
    4. Clean invalid numeric values
    5. Reduce unnecessary memory usage
    6. Save the cleaned dataset

Important:
    This file does NOT perform:
        - Feature engineering
        - Categorical encoding
        - Graph construction
        - GNN model training

Those tasks are handled by separate modules.
===============================================================================
"""

# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path
import logging

import numpy as np
import pandas as pd

# Import our DataLoader class (supports both project-root and script-dir execution)
try:
    from preprocessing.data_loader import DataLoader
except ModuleNotFoundError:
    from data_loader import DataLoader


# =============================================================================
# LOGGER CONFIGURATION
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# =============================================================================
# DATA CLEANER CLASS
# =============================================================================

class DataCleaner:
    """
    Responsible for cleaning the merged fraud detection dataset.
    """

    # -------------------------------------------------------------------------
    # CONSTRUCTOR
    # -------------------------------------------------------------------------
    def __init__(self, output_path: str = "dataset/cleaned_data.csv") -> None:
        """
        Initialize the DataCleaner.

        Parameters
        ----------
        output_path : str
            Location where cleaned data will be saved.
        """

        # Convert output path into a Path object.
        self.output_path = Path(output_path)

    # -------------------------------------------------------------------------
    # CHECK REQUIRED COLUMNS
    # -------------------------------------------------------------------------
    @staticmethod
    def validate_columns(df: pd.DataFrame) -> None:
        """
        Check whether important columns exist in the dataset.

        Required columns:
            - TransactionID
            - TransactionAmt
            - isFraud
        """

        required_columns = [
            "TransactionID",
            "TransactionAmt",
            "isFraud"
        ]

        # Find columns that are missing.
        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        # Stop the program if required columns are missing.
        if missing_columns:
            raise ValueError(
                f"Required columns are missing: {missing_columns}"
            )

        logger.info("Required columns validated successfully.")

    # -------------------------------------------------------------------------
    # REMOVE DUPLICATES
    # -------------------------------------------------------------------------
    @staticmethod
    def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate transaction records.
        """

        before = len(df)

        # Remove completely duplicated rows.
        df = df.drop_duplicates()

        after = len(df)

        removed = before - after

        logger.info(
            f"Duplicate rows removed: {removed}"
        )

        return df

    # -------------------------------------------------------------------------
    # CLEAN NUMERIC VALUES
    # -------------------------------------------------------------------------
    @staticmethod
    def clean_numeric_values(df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean invalid numeric values.

        Infinite values:
            +inf
            -inf

        are replaced with NaN.
        """

        # Replace positive and negative infinity with NaN.
        df = df.replace(
            [np.inf, -np.inf],
            np.nan
        )

        logger.info(
            "Infinite numeric values replaced with NaN."
        )

        return df

    # -------------------------------------------------------------------------
    # HANDLE MISSING VALUES
    # -------------------------------------------------------------------------
    @staticmethod
    def handle_missing_values(
        df: pd.DataFrame,
        missing_threshold: float = 0.95
    ) -> pd.DataFrame:
        """
        Remove columns having extremely high missing-value percentage.

        Parameters
        ----------
        df : pandas.DataFrame
            Input dataset.

        missing_threshold : float
            Maximum allowed missing-value ratio.

            Example:
                0.95 = 95%

        Returns
        -------
        pandas.DataFrame
            Dataset after removing extremely sparse columns.
        """

        logger.info(
            "Checking missing values..."
        )

        # Calculate missing percentage for every column.
        missing_ratio = df.isnull().mean()

        # Select columns with more missing values than threshold.
        columns_to_drop = missing_ratio[
            missing_ratio > missing_threshold
        ].index.tolist()

        # Remove extremely sparse columns.
        if columns_to_drop:

            df = df.drop(
                columns=columns_to_drop
            )

            logger.info(
                f"Removed {len(columns_to_drop)} "
                f"columns with more than "
                f"{missing_threshold * 100:.0f}% missing values."
            )

        else:

            logger.info(
                "No extremely sparse columns found."
            )

        return df

    # -------------------------------------------------------------------------
    # HANDLE IMPORTANT NUMERIC MISSING VALUES
    # -------------------------------------------------------------------------
    @staticmethod
    def fill_numeric_missing_values(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Fill missing values in important numeric columns.

        Median is used because it is less sensitive to extreme values
        than the mean.
        """

        numeric_columns = [
            "TransactionAmt"
        ]

        for column in numeric_columns:

            if column in df.columns:

                median_value = df[column].median()

                df[column] = df[column].fillna(
                    median_value
                )

                logger.info(
                    f"Filled missing values in {column} "
                    f"using median: {median_value}"
                )

        return df

    # -------------------------------------------------------------------------
    # CLEAN TRANSACTION ID
    # -------------------------------------------------------------------------
    @staticmethod
    def clean_transaction_id(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Validate TransactionID.

        TransactionID should be unique for transaction records.
        """

        if "TransactionID" not in df.columns:
            return df

        # Check duplicated TransactionIDs.
        duplicate_ids = df["TransactionID"].duplicated().sum()

        if duplicate_ids > 0:

            logger.warning(
                f"Found {duplicate_ids} duplicated TransactionIDs."
            )

            # Keep the first occurrence.
            df = df.drop_duplicates(
                subset=["TransactionID"],
                keep="first"
            )

        else:

            logger.info(
                "TransactionID values are unique."
            )

        return df

    # -------------------------------------------------------------------------
    # OPTIMIZE MEMORY
    # -------------------------------------------------------------------------
    @staticmethod
    def optimize_memory(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Reduce DataFrame memory usage.

        Smaller integer/float types are used where possible.
        """

        before_memory = df.memory_usage(
            deep=True
        ).sum() / 1024**2

        # Downcast numeric columns.
        for column in df.select_dtypes(
            include=["int64"]
        ).columns:

            df[column] = pd.to_numeric(
                df[column],
                downcast="integer"
            )

        for column in df.select_dtypes(
            include=["float64"]
        ).columns:

            df[column] = pd.to_numeric(
                df[column],
                downcast="float"
            )

        after_memory = df.memory_usage(
            deep=True
        ).sum() / 1024**2

        logger.info(
            f"Memory usage: "
            f"{before_memory:.2f} MB -> "
            f"{after_memory:.2f} MB"
        )

        return df

    # -------------------------------------------------------------------------
    # SAVE CLEANED DATA
    # -------------------------------------------------------------------------
    def save_data(
        self,
        df: pd.DataFrame
    ) -> None:
        """
        Save cleaned DataFrame as CSV.
        """

        # Create parent directory if it does not exist.
        self.output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Save DataFrame.
        df.to_csv(
            self.output_path,
            index=False
        )

        logger.info(
            f"Cleaned dataset saved to: "
            f"{self.output_path}"
        )

    # -------------------------------------------------------------------------
    # COMPLETE CLEANING PIPELINE
    # -------------------------------------------------------------------------
    def clean(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Execute complete data-cleaning pipeline.
        """

        logger.info(
            "Starting data cleaning pipeline..."
        )

        # -------------------------------------------------------------
        # STEP 1: Validate important columns
        # -------------------------------------------------------------
        self.validate_columns(df)

        # -------------------------------------------------------------
        # STEP 2: Remove completely duplicated rows
        # -------------------------------------------------------------
        df = self.remove_duplicates(df)

        # -------------------------------------------------------------
        # STEP 3: Clean invalid numeric values
        # -------------------------------------------------------------
        df = self.clean_numeric_values(df)

        # -------------------------------------------------------------
        # STEP 4: Remove extremely sparse columns
        # -------------------------------------------------------------
        df = self.handle_missing_values(df)

        # -------------------------------------------------------------
        # STEP 5: Fill missing TransactionAmt values
        # -------------------------------------------------------------
        df = self.fill_numeric_missing_values(df)

        # -------------------------------------------------------------
        # STEP 6: Validate TransactionID
        # -------------------------------------------------------------
        df = self.clean_transaction_id(df)

        # -------------------------------------------------------------
        # STEP 7: Optimize memory
        # -------------------------------------------------------------
        df = self.optimize_memory(df)

        logger.info(
            "Data cleaning completed successfully."
        )

        return df


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def main():
    """
    Test the complete data-cleaning pipeline.
    """

    try:

        # -------------------------------------------------------------
        # STEP 1: Load raw/merged dataset
        # -------------------------------------------------------------
        loader = DataLoader()

        df = loader.load_data()

        logger.info(
            f"Raw merged dataset shape: {df.shape}"
        )

        # -------------------------------------------------------------
        # STEP 2: Create DataCleaner object
        # -------------------------------------------------------------
        cleaner = DataCleaner()

        # -------------------------------------------------------------
        # STEP 3: Clean dataset
        # -------------------------------------------------------------
        cleaned_df = cleaner.clean(df)

        # -------------------------------------------------------------
        # STEP 4: Display final shape
        # -------------------------------------------------------------
        logger.info(
            f"Cleaned dataset shape: {cleaned_df.shape}"
        )

        # -------------------------------------------------------------
        # STEP 5: Save cleaned dataset
        # -------------------------------------------------------------
        cleaner.save_data(cleaned_df)

        logger.info(
            "Cleaning pipeline finished successfully."
        )

    except Exception as error:

        logger.error(
            f"Data cleaning failed: {error}"
        )


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    main()