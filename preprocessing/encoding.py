"""
===============================================================================
File Name   : encoding.py
Project     : FinGuard AI

Purpose:
    Convert categorical features into numerical values so that they can be
    used by Machine Learning and Graph Neural Network models.

Responsibilities:
    1. Detect categorical columns.
    2. Handle missing categorical values.
    3. Convert categorical values into numeric values.
    4. Keep the encoders for future prediction/inference.
    5. Encode train/test data consistently.
    6. Save and load encoders.

Important:
    This file is responsible ONLY for encoding.

    It does NOT:
        - Load raw CSV files
        - Remove duplicates
        - Build graphs
        - Train the GNN model
        - Make predictions

===============================================================================
"""

# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path
import logging
import pickle
from typing import Dict, List, Optional, Tuple

import pandas as pd
import numpy as np

from sklearn.preprocessing import LabelEncoder


# =============================================================================
# LOGGER CONFIGURATION
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# =============================================================================
# ENCODER CLASS
# =============================================================================

class DataEncoder:
    """
    Encode categorical columns into numerical values.

    Example:

        Before encoding:

            ProductCD
            ---------
            W
            C
            R
            S

        After encoding:

            ProductCD
            ---------
            3
            0
            1
            2

    The encoders are stored so that exactly the same mapping can be used
    later when new/unseen data is provided to the model.
    """

    # -------------------------------------------------------------------------
    # CONSTRUCTOR
    # -------------------------------------------------------------------------

    def __init__(
        self,
        categorical_columns: Optional[List[str]] = None
    ) -> None:
        """
        Initialize the encoder.

        Parameters
        ----------
        categorical_columns : list[str], optional
            Specific columns that should be encoded.

            If None:
                Categorical columns will be detected automatically.
        """

        # Store user-provided categorical columns.
        self.categorical_columns = categorical_columns

        # Dictionary used to store one LabelEncoder per column.
        #
        # Example:
        #
        # {
        #     "ProductCD": LabelEncoder(...),
        #     "card4": LabelEncoder(...),
        #     "DeviceType": LabelEncoder(...)
        # }
        self.encoders: Dict[str, LabelEncoder] = {}

    # -------------------------------------------------------------------------
    # FIND CATEGORICAL COLUMNS
    # -------------------------------------------------------------------------

    def get_categorical_columns(
        self,
        df: pd.DataFrame
    ) -> List[str]:
        """
        Find categorical columns in the DataFrame.

        Parameters
        ----------
        df : pandas.DataFrame
            Input dataset.

        Returns
        -------
        list[str]
            List of categorical column names.
        """

        # If user has explicitly provided columns,
        # use those columns instead of automatic detection.
        if self.categorical_columns is not None:

            # Only keep columns that actually exist in DataFrame.
            columns = [
                column
                for column in self.categorical_columns
                if column in df.columns
            ]

            return columns

        # Automatically detect object/category columns.
        categorical_columns = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

        logger.info(
            f"Detected {len(categorical_columns)} categorical columns."
        )

        return categorical_columns

    # -------------------------------------------------------------------------
    # PREPARE CATEGORICAL VALUES
    # -------------------------------------------------------------------------

    @staticmethod
    def _prepare_column(
        series: pd.Series
    ) -> pd.Series:
        """
        Prepare one categorical column before encoding.

        Missing values are converted into the string 'MISSING'.

        Everything is converted to string so that LabelEncoder receives
        consistent input types.
        """

        # Replace NaN / None with a fixed category.
        series = series.fillna("MISSING")

        # Convert values to string.
        series = series.astype(str)

        return series

    # -------------------------------------------------------------------------
    # FIT ENCODERS
    # -------------------------------------------------------------------------

    def fit(
        self,
        df: pd.DataFrame
    ) -> "DataEncoder":
        """
        Learn category-to-number mappings from the dataset.

        Example:

            Chrome  -> 0
            Edge    -> 1
            Firefox -> 2

        Parameters
        ----------
        df : pandas.DataFrame
            Training dataset.

        Returns
        -------
        DataEncoder
            The fitted encoder object.
        """

        # Find categorical columns.
        columns = self.get_categorical_columns(df)

        logger.info(
            f"Fitting encoders for {len(columns)} columns..."
        )

        # Train one encoder for every categorical column.
        for column in columns:

            # Prepare the column.
            values = self._prepare_column(df[column])

            # Create a new LabelEncoder.
            encoder = LabelEncoder()

            # Learn unique categories.
            encoder.fit(values)

            # Store encoder for this column.
            self.encoders[column] = encoder

            logger.info(
                f"Encoder fitted: {column} "
                f"({len(encoder.classes_)} categories)"
            )

        return self

    # -------------------------------------------------------------------------
    # TRANSFORM DATA
    # -------------------------------------------------------------------------

    def transform(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Transform categorical columns into numerical values.

        IMPORTANT:
            fit() must be called before transform().

        Parameters
        ----------
        df : pandas.DataFrame
            Dataset to encode.

        Returns
        -------
        pandas.DataFrame
            Encoded DataFrame.
        """

        # Make a copy so that the original DataFrame is not modified.
        encoded_df = df.copy()

        # Make sure encoders already exist.
        if not self.encoders:
            raise RuntimeError(
                "Encoders are not fitted. "
                "Call fit() before transform()."
            )

        # Process every fitted categorical column.
        for column, encoder in self.encoders.items():

            # If column does not exist in new DataFrame,
            # skip it with a warning.
            if column not in encoded_df.columns:

                logger.warning(
                    f"Column '{column}' not found. Skipping."
                )

                continue

            # Prepare values.
            values = self._prepare_column(
                encoded_df[column]
            )

            # -------------------------------------------------------------
            # Handle unseen categories
            # -------------------------------------------------------------
            #
            # Example:
            #
            # Training data:
            # Chrome
            # Edge
            #
            # New data:
            # Safari
            #
            # LabelEncoder does not understand Safari.
            #
            # Therefore, unseen values are temporarily mapped to
            # the special value "UNKNOWN".
            # -------------------------------------------------------------

            known_classes = set(
                encoder.classes_
            )

            values = values.apply(
                lambda value:
                value
                if value in known_classes
                else "UNKNOWN"
            )

            # If UNKNOWN is not already known by encoder,
            # add a safe numerical value manually.
            #
            # We use -1 for unseen categories.
            encoded_values = np.array(
                [
                    encoder.transform([value])[0]
                    if value in known_classes
                    else -1
                    for value in values
                ],
                dtype=np.int64
            )

            # Replace original categorical column
            # with numerical values.
            encoded_df[column] = encoded_values

        logger.info("Categorical encoding completed.")

        return encoded_df

    # -------------------------------------------------------------------------
    # FIT + TRANSFORM
    # -------------------------------------------------------------------------

    def fit_transform(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Fit encoders and transform the same dataset.

        This method is normally used for training data.
        """

        # Learn mappings.
        self.fit(df)

        # Apply mappings.
        return self.transform(df)

    # -------------------------------------------------------------------------
    # SAVE ENCODERS
    # -------------------------------------------------------------------------

    def save(
        self,
        file_path: str = "saved_models/encoders.pkl"
    ) -> None:
        """
        Save fitted encoders to disk.

        Parameters
        ----------
        file_path : str
            Location where encoder information will be saved.
        """

        # Convert string path into Path object.
        path = Path(file_path)

        # Create parent folder if it does not exist.
        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Save encoder object using pickle.
        with open(path, "wb") as file:

            pickle.dump(
                self.encoders,
                file
            )

        logger.info(
            f"Encoders saved to: {path}"
        )

    # -------------------------------------------------------------------------
    # LOAD ENCODERS
    # -------------------------------------------------------------------------

    def load(
        self,
        file_path: str = "saved_models/encoders.pkl"
    ) -> None:
        """
        Load previously saved encoders.

        Parameters
        ----------
        file_path : str
            Location of saved encoder file.
        """

        path = Path(file_path)

        # Check whether encoder file exists.
        if not path.exists():

            raise FileNotFoundError(
                f"Encoder file not found: {path}"
            )

        # Load encoders from disk.
        with open(path, "rb") as file:

            self.encoders = pickle.load(file)

        logger.info(
            f"Encoders loaded from: {path}"
        )


# =============================================================================
# SIMPLE TEST FUNCTION
# =============================================================================

def main():
    """
    Test DataEncoder using a small sample dataset.

    This is only for testing the encoding module.
    """

    # -------------------------------------------------------------------------
    # Create sample data
    # -------------------------------------------------------------------------

    sample_data = pd.DataFrame(
        {
            "ProductCD": [
                "W",
                "C",
                "R",
                "W",
                None
            ],

            "DeviceType": [
                "mobile",
                "desktop",
                "mobile",
                None,
                "tablet"
            ],

            "TransactionAmt": [
                100.50,
                250.00,
                50.25,
                900.00,
                75.00
            ]
        }
    )

    print("\nOriginal Data")
    print("-" * 60)
    print(sample_data)

    # -------------------------------------------------------------------------
    # Create encoder object
    # -------------------------------------------------------------------------

    encoder = DataEncoder()

    # -------------------------------------------------------------------------
    # Fit + Transform
    # -------------------------------------------------------------------------

    encoded_data = encoder.fit_transform(
        sample_data
    )

    print("\nEncoded Data")
    print("-" * 60)
    print(encoded_data)

    # -------------------------------------------------------------------------
    # Display learned mappings
    # -------------------------------------------------------------------------

    print("\nLearned Encoders")
    print("-" * 60)

    for column, column_encoder in encoder.encoders.items():

        print(f"\nColumn: {column}")

        for number, category in enumerate(
            column_encoder.classes_
        ):

            print(
                f"    {category} -> {number}"
            )


# =============================================================================
# PROGRAM ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    main()