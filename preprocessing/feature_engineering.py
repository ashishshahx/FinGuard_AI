"""
===============================================================================
File Name   : feature_engineering.py
Project     : FinGuard AI
Author      : Abhay Raj Vishwakarma

Description:
    This module creates useful features from the cleaned IEEE-CIS
    fraud detection dataset.

Responsibilities:
    1. Create transaction amount features
    2. Extract time-based features
    3. Create card-related features
    4. Create device-related features
    5. Create email-domain features
    6. Create frequency-based fraud features
    7. Create interaction features
    8. Save the final feature-engineered dataset

Important:
    This file does NOT perform:
        - Categorical encoding
        - Graph construction
        - GNN training
        - Model prediction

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


# =============================================================================
# LOGGER CONFIGURATION
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# =============================================================================
# FEATURE ENGINEER CLASS
# =============================================================================

class FeatureEngineer:
    """
    Create useful machine-learning features from cleaned transaction data.
    """

    # -------------------------------------------------------------------------
    # CONSTRUCTOR
    # -------------------------------------------------------------------------
    def __init__(
        self,
        output_path: str = "dataset/feature_engineered.csv"
    ) -> None:
        """
        Initialize FeatureEngineer.

        Parameters
        ----------
        output_path : str
            Location where the final feature-engineered dataset
            will be saved.
        """

        # Convert string path into a Path object.
        self.output_path = Path(output_path)

    # =========================================================================
    # 1. TRANSACTION AMOUNT FEATURES
    # =========================================================================

    @staticmethod
    def create_amount_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create features based on TransactionAmt.
        """

        logger.info(
            "Creating transaction amount features..."
        )

        # Make sure TransactionAmt exists.
        if "TransactionAmt" not in df.columns:

            logger.warning(
                "TransactionAmt column not found."
            )

            return df

        # ---------------------------------------------------------------------
        # Log-transformed transaction amount
        # ---------------------------------------------------------------------
        #
        # Fraud datasets can contain very large transaction amounts.
        # log1p(x) = log(1 + x)
        #
        # It reduces the effect of extreme values.
        # ---------------------------------------------------------------------

        df["Amount_Log"] = np.log1p(
            df["TransactionAmt"].clip(lower=0)
        )

        # ---------------------------------------------------------------------
        # Transaction amount categories
        # ---------------------------------------------------------------------
        #
        # Small, medium and large transaction groups.
        # These are simple additional signals for the model.
        # ---------------------------------------------------------------------

        df["Amount_Category"] = pd.cut(
            df["TransactionAmt"],
            bins=[
                -np.inf,
                10,
                50,
                100,
                500,
                1000,
                np.inf
            ],
            labels=[
                "very_low",
                "low",
                "medium",
                "high",
                "very_high",
                "extreme"
            ]
        )

        logger.info(
            "Amount features created."
        )

        return df

    # =========================================================================
    # 2. TIME FEATURES
    # =========================================================================

    @staticmethod
    def create_time_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Extract useful time-related features from TransactionDT.

        IEEE-CIS TransactionDT is a time offset rather than a normal
        datetime column.
        """

        logger.info(
            "Creating time features..."
        )

        if "TransactionDT" not in df.columns:

            logger.warning(
                "TransactionDT column not found."
            )

            return df

        # ---------------------------------------------------------------------
        # Convert seconds into approximate time components.
        # ---------------------------------------------------------------------

        seconds = df["TransactionDT"]

        # Seconds in one day.
        seconds_per_day = 24 * 60 * 60

        # Seconds within the current day.
        seconds_in_day = seconds % seconds_per_day

        # Approximate hour of transaction.
        df["Transaction_Hour"] = (
            seconds_in_day // 3600
        ).astype("int16")

        # Approximate day index.
        df["Transaction_Day"] = (
            seconds // seconds_per_day
        ).astype("int32")

        # ---------------------------------------------------------------------
        # Day/Night indicator
        # ---------------------------------------------------------------------

        df["Is_Night"] = (
            (df["Transaction_Hour"] < 6)
            |
            (df["Transaction_Hour"] >= 22)
        ).astype("int8")

        # ---------------------------------------------------------------------
        # Weekend cannot be reliably inferred as calendar weekday from
        # TransactionDT alone without a known reference date.
        #
        # Therefore we intentionally do NOT create "Is_Weekend".
        # ---------------------------------------------------------------------

        logger.info(
            "Time features created."
        )

        return df

    # =========================================================================
    # 3. CARD FEATURES
    # =========================================================================

    @staticmethod
    def create_card_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create card-related frequency features.

        The IEEE-CIS dataset contains several card fields such as:
            card1, card2, card3, card4, card5, card6
        """

        logger.info(
            "Creating card features..."
        )

        card_columns = [
            "card1",
            "card2",
            "card3",
            "card4",
            "card5",
            "card6"
        ]

        # Only use columns that actually exist.
        existing_card_columns = [
            column
            for column in card_columns
            if column in df.columns
        ]

        if not existing_card_columns:

            logger.warning(
                "No card columns found."
            )

            return df

        # ---------------------------------------------------------------------
        # Number of missing card fields.
        # ---------------------------------------------------------------------

        df["Card_Missing_Count"] = (
            df[existing_card_columns]
            .isnull()
            .sum(axis=1)
        )

        # ---------------------------------------------------------------------
        # Create a combined card identifier.
        #
        # This helps us later when building transaction relationships.
        # ---------------------------------------------------------------------

        df["Card_ID"] = (
            df[existing_card_columns]
            .astype("string")
            .fillna("UNKNOWN")
            .agg("_".join, axis=1)
        )

        # ---------------------------------------------------------------------
        # How many transactions use the same card combination?
        #
        # transform("count") preserves the original number of rows.
        # ---------------------------------------------------------------------

        df["Card_Frequency"] = (
            df.groupby("Card_ID")["TransactionID"]
            .transform("count")
        )

        # ---------------------------------------------------------------------
        # High-frequency card indicator.
        # ---------------------------------------------------------------------

        df["High_Frequency_Card"] = (
            df["Card_Frequency"] >= 10
        ).astype("int8")

        logger.info(
            "Card features created."
        )

        return df

    # =========================================================================
    # 4. DEVICE FEATURES
    # =========================================================================

    @staticmethod
    def create_device_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create device-related features.

        DeviceInfo can be useful for identifying multiple transactions
        originating from the same device.
        """

        logger.info(
            "Creating device features..."
        )

        if "DeviceInfo" not in df.columns:

            logger.warning(
                "DeviceInfo column not found."
            )

            return df

        # Replace missing device information.
        df["DeviceInfo"] = (
            df["DeviceInfo"]
            .astype("string")
            .fillna("UNKNOWN_DEVICE")
        )

        # ---------------------------------------------------------------------
        # Count how many transactions use each device.
        # ---------------------------------------------------------------------

        df["Device_Frequency"] = (
            df.groupby("DeviceInfo")["TransactionID"]
            .transform("count")
        )

        # ---------------------------------------------------------------------
        # Flag devices used unusually frequently.
        # ---------------------------------------------------------------------

        df["High_Frequency_Device"] = (
            df["Device_Frequency"] >= 10
        ).astype("int8")

        logger.info(
            "Device features created."
        )

        return df

    # =========================================================================
    # 5. EMAIL FEATURES
    # =========================================================================

    @staticmethod
    def create_email_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create email-domain related features.
        """

        logger.info(
            "Creating email features..."
        )

        email_columns = [
            "P_emaildomain",
            "R_emaildomain"
        ]

        existing_email_columns = [
            column
            for column in email_columns
            if column in df.columns
        ]

        if not existing_email_columns:

            logger.warning(
                "No email-domain columns found."
            )

            return df

        # ---------------------------------------------------------------------
        # Count missing email information.
        # ---------------------------------------------------------------------

        df["Email_Missing_Count"] = (
            df[existing_email_columns]
            .isnull()
            .sum(axis=1)
        )

        # ---------------------------------------------------------------------
        # Compare purchaser and receiver email domains.
        # ---------------------------------------------------------------------

        if (
            "P_emaildomain" in df.columns
            and
            "R_emaildomain" in df.columns
        ):

            df["Email_Domain_Match"] = (
                df["P_emaildomain"]
                ==
                df["R_emaildomain"]
            ).astype("int8")

        logger.info(
            "Email features created."
        )

        return df

    # =========================================================================
    # 6. FREQUENCY FEATURES
    # =========================================================================

    @staticmethod
    def create_frequency_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create frequency-based features.

        Frequency features are useful because unusual repeated usage
        of an identifier can be a signal of suspicious activity.
        """

        logger.info(
            "Creating frequency features..."
        )

        # ---------------------------------------------------------------------
        # Product frequency
        # ---------------------------------------------------------------------

        if "ProductCD" in df.columns:

            df["Product_Frequency"] = (
                df.groupby("ProductCD")["TransactionID"]
                .transform("count")
            )

        # ---------------------------------------------------------------------
        # Address frequency
        # ---------------------------------------------------------------------

        if "addr1" in df.columns:

            df["Address_Frequency"] = (
                df.groupby("addr1")["TransactionID"]
                .transform("count")
            )

        # ---------------------------------------------------------------------
        # Card + Address combination
        # ---------------------------------------------------------------------

        if (
            "card1" in df.columns
            and
            "addr1" in df.columns
        ):

            df["Card_Address_ID"] = (
                df["card1"]
                .astype("string")
                .fillna("UNKNOWN")
                + "_"
                +
                df["addr1"]
                .astype("string")
                .fillna("UNKNOWN")
            )

            df["Card_Address_Frequency"] = (
                df.groupby("Card_Address_ID")[
                    "TransactionID"
                ].transform("count")
            )

        logger.info(
            "Frequency features created."
        )

        return df

    # =========================================================================
    # 7. TRANSACTION INTERACTION FEATURES
    # =========================================================================

    @staticmethod
    def create_interaction_features(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Create interactions between important fraud-related variables.
        """

        logger.info(
            "Creating interaction features..."
        )

        # ---------------------------------------------------------------------
        # Amount per card usage.
        # ---------------------------------------------------------------------

        if (
            "TransactionAmt" in df.columns
            and
            "Card_Frequency" in df.columns
        ):

            df["Amount_Per_Card_Frequency"] = (
                df["TransactionAmt"]
                /
                (df["Card_Frequency"] + 1)
            )

        # ---------------------------------------------------------------------
        # Device + card relationship.
        #
        # This is particularly useful later when constructing a graph.
        # ---------------------------------------------------------------------

        if (
            "Card_ID" in df.columns
            and
            "DeviceInfo" in df.columns
        ):

            df["Card_Device_ID"] = (
                df["Card_ID"]
                .astype("string")
                +
                "_"
                +
                df["DeviceInfo"]
                .astype("string")
            )

            df["Card_Device_Frequency"] = (
                df.groupby("Card_Device_ID")[
                    "TransactionID"
                ].transform("count")
            )

        logger.info(
            "Interaction features created."
        )

        return df

    # =========================================================================
    # 8. CREATE ALL FEATURES
    # =========================================================================

    def create_features(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Execute the complete feature-engineering pipeline.
        """

        logger.info(
            "Starting feature-engineering pipeline..."
        )

        # Make a copy so that the original DataFrame is not modified
        # unexpectedly outside this pipeline.
        df = df.copy()

        # ---------------------------------------------------------------------
        # Step 1: Amount features
        # ---------------------------------------------------------------------

        df = self.create_amount_features(df)

        # ---------------------------------------------------------------------
        # Step 2: Time features
        # ---------------------------------------------------------------------

        df = self.create_time_features(df)

        # ---------------------------------------------------------------------
        # Step 3: Card features
        # ---------------------------------------------------------------------

        df = self.create_card_features(df)

        # ---------------------------------------------------------------------
        # Step 4: Device features
        # ---------------------------------------------------------------------

        df = self.create_device_features(df)

        # ---------------------------------------------------------------------
        # Step 5: Email features
        # ---------------------------------------------------------------------

        df = self.create_email_features(df)

        # ---------------------------------------------------------------------
        # Step 6: Frequency features
        # ---------------------------------------------------------------------

        df = self.create_frequency_features(df)

        # ---------------------------------------------------------------------
        # Step 7: Interaction features
        # ---------------------------------------------------------------------

        df = self.create_interaction_features(df)

        logger.info(
            f"Feature engineering completed. "
            f"Final shape: {df.shape}"
        )

        return df

    # =========================================================================
    # 9. SAVE DATA
    # =========================================================================

    def save_data(
        self,
        df: pd.DataFrame
    ) -> None:
        """
        Save feature-engineered dataset.
        """

        # Create output directory if it does not exist.
        self.output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Save the DataFrame.
        df.to_csv(
            self.output_path,
            index=False
        )

        logger.info(
            f"Feature-engineered dataset saved to: "
            f"{self.output_path}"
        )


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def main():
    """
    Test the complete feature-engineering pipeline.
    """

    try:

        # ---------------------------------------------------------------------
        # STEP 1: Load cleaned dataset
        # ---------------------------------------------------------------------

        input_path = Path(
            "dataset/cleaned_data.csv"
        )

        if not input_path.exists():

            raise FileNotFoundError(
                f"Cleaned dataset not found: {input_path}"
            )

        logger.info(
            f"Loading cleaned dataset from: {input_path}"
        )

        df = pd.read_csv(
            input_path
        )

        logger.info(
            f"Input dataset shape: {df.shape}"
        )

        # ---------------------------------------------------------------------
        # STEP 2: Create FeatureEngineer object
        # ---------------------------------------------------------------------

        engineer = FeatureEngineer()

        # ---------------------------------------------------------------------
        # STEP 3: Create features
        # ---------------------------------------------------------------------

        feature_df = engineer.create_features(
            df
        )

        # ---------------------------------------------------------------------
        # STEP 4: Save final dataset
        # ---------------------------------------------------------------------

        engineer.save_data(
            feature_df
        )

        logger.info(
            "Feature-engineering pipeline finished successfully."
        )

    except Exception as error:

        logger.error(
            f"Feature engineering failed: {error}"
        )


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    main()