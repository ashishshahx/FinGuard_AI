"""
===============================================================================
File Name   : data_loader.py
Project     : FinGuard AI
Author      : Abhay Raj Vishwakarma

Description :
    This module is responsible for loading and preparing the fraud detection
    datasets.

    Responsibilities:
    1. Load train_transaction.csv
    2. Load train_identity.csv
    3. Merge both datasets using TransactionID
    4. Save merged dataset as processed.csv
    5. Return the merged DataFrame
    6. Display basic dataset information

===============================================================================
"""


# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path
import logging

import pandas as pd


# =============================================================================
# LOGGER CONFIGURATION
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s | %(name)s"
)

logger = logging.getLogger(__name__)


# =============================================================================
# DATA LOADER CLASS
# =============================================================================

class DataLoader:
    """
    Loads, merges and saves fraud detection datasets.

    Attributes
    ----------
    dataset_path : Path
        Path of dataset folder.

    transaction_file : Path
        Path of transaction CSV file.

    identity_file : Path
        Path of identity CSV file.

    processed_file : Path
        Path where merged processed dataset will be saved.
    """

    # -------------------------------------------------------------------------
    # Constructor
    # -------------------------------------------------------------------------

    def __init__(
        self,
        dataset_path: str = "dataset"
    ) -> None:
        """
        Initialize dataset paths.

        Parameters
        ----------
        dataset_path : str
            Folder containing dataset files.
        """

        # Convert dataset path into Path object
        self.dataset_path = Path(dataset_path)

        # Path of transaction dataset
        self.transaction_file = (
            self.dataset_path / "train_transaction.csv"
        )

        # Path of identity dataset
        self.identity_file = (
            self.dataset_path / "train_identity.csv"
        )

        # Path of processed dataset
        self.processed_file = (
            self.dataset_path / "processed.csv"
        )

        # Create dataset folder if it does not exist
        self.dataset_path.mkdir(
            parents=True,
            exist_ok=True
        )


    # -------------------------------------------------------------------------
    # Check Whether File Exists
    # -------------------------------------------------------------------------

    @staticmethod
    def _check_file(
        file_path: Path
    ) -> None:
        """
        Check whether a file exists.

        Parameters
        ----------
        file_path : Path
            File path to check.

        Raises
        ------
        FileNotFoundError
            If file does not exist.
        """

        if not file_path.exists():

            raise FileNotFoundError(
                f"Dataset not found : {file_path}"
            )


    # -------------------------------------------------------------------------
    # Load Transaction Dataset
    # -------------------------------------------------------------------------

    def load_transaction_data(
        self
    ) -> pd.DataFrame:
        """
        Load transaction dataset.

        Returns
        -------
        pandas.DataFrame
            Transaction dataset.
        """

        # Check whether transaction file exists
        self._check_file(
            self.transaction_file
        )

        logger.info(
            "Loading transaction dataset..."
        )

        # Read transaction CSV
        transaction_df = pd.read_csv(
            self.transaction_file
        )

        logger.info(
            f"Transaction Shape : "
            f"{transaction_df.shape}"
        )

        return transaction_df


    # -------------------------------------------------------------------------
    # Load Identity Dataset
    # -------------------------------------------------------------------------

    def load_identity_data(
        self
    ) -> pd.DataFrame:
        """
        Load identity dataset.

        Returns
        -------
        pandas.DataFrame
            Identity dataset.
        """

        # Check whether identity file exists
        self._check_file(
            self.identity_file
        )

        logger.info(
            "Loading identity dataset..."
        )

        # Read identity CSV
        identity_df = pd.read_csv(
            self.identity_file
        )

        logger.info(
            f"Identity Shape : "
            f"{identity_df.shape}"
        )

        return identity_df


    # -------------------------------------------------------------------------
    # Merge Both Datasets
    # -------------------------------------------------------------------------

    def load_data(
        self
    ) -> pd.DataFrame:
        """
        Load and merge transaction and identity datasets.

        The two datasets are merged using TransactionID.

        Returns
        -------
        pandas.DataFrame
            Merged dataset.
        """

        logger.info(
            "Starting dataset loading process..."
        )


        # =====================================================================
        # STEP 1: Load transaction dataset
        # =====================================================================

        transaction_df = (
            self.load_transaction_data()
        )


        # =====================================================================
        # STEP 2: Load identity dataset
        # =====================================================================

        identity_df = (
            self.load_identity_data()
        )


        # =====================================================================
        # STEP 3: Check TransactionID
        # =====================================================================

        if "TransactionID" not in transaction_df.columns:

            raise KeyError(
                "TransactionID column not found "
                "in train_transaction.csv"
            )

        if "TransactionID" not in identity_df.columns:

            raise KeyError(
                "TransactionID column not found "
                "in train_identity.csv"
            )


        # =====================================================================
        # STEP 4: Merge datasets
        # =====================================================================

        logger.info(
            "Merging transaction and identity datasets..."
        )

        merged_df = transaction_df.merge(
            identity_df,
            how="left",
            on="TransactionID"
        )


        # =====================================================================
        # STEP 5: Display merged dataset shape
        # =====================================================================

        logger.info(
            f"Merged Dataset Shape : "
            f"{merged_df.shape}"
        )


        # =====================================================================
        # STEP 6: Save processed dataset
        # =====================================================================

        logger.info(
            "Saving processed dataset..."
        )

        merged_df.to_csv(
            self.processed_file,
            index=False
        )


        # =====================================================================
        # STEP 7: Confirm file saved
        # =====================================================================

        if self.processed_file.exists():

            logger.info(
                f"Processed dataset saved successfully : "
                f"{self.processed_file}"
            )

        else:

            logger.error(
                "Failed to create processed.csv"
            )


        # =====================================================================
        # STEP 8: Return merged DataFrame
        # =====================================================================

        return merged_df


    # -------------------------------------------------------------------------
    # Load Existing Processed Dataset
    # -------------------------------------------------------------------------

    def load_processed_data(
        self
    ) -> pd.DataFrame:
        """
        Load already processed dataset.

        If processed.csv does not exist, the method
        creates it automatically by calling load_data().

        Returns
        -------
        pandas.DataFrame
            Processed dataset.
        """

        # Check whether processed file exists
        if not self.processed_file.exists():

            logger.warning(
                "processed.csv not found."
            )

            logger.info(
                "Creating processed.csv..."
            )

            return self.load_data()


        # =====================================================================
        # Load existing processed file
        # =====================================================================

        logger.info(
            "Loading existing processed dataset..."
        )

        processed_df = pd.read_csv(
            self.processed_file
        )

        logger.info(
            f"Processed Dataset Shape : "
            f"{processed_df.shape}"
        )

        return processed_df


    # -------------------------------------------------------------------------
    # Display Dataset Information
    # -------------------------------------------------------------------------

    @staticmethod
    def dataset_info(
        df: pd.DataFrame
    ) -> None:
        """
        Display basic dataset information.

        Parameters
        ----------
        df : pandas.DataFrame
            Dataset to inspect.
        """

        print(
            "\n" + "=" * 70
        )

        print(
            "DATASET INFORMATION"
        )

        print(
            "=" * 70
        )


        # =====================================================================
        # Dataset Shape
        # =====================================================================

        print(
            f"Rows    : {df.shape[0]}"
        )

        print(
            f"Columns : {df.shape[1]}"
        )


        # =====================================================================
        # Column Names
        # =====================================================================

        print(
            "\nColumn Names"
        )

        print(
            "-" * 70
        )

        print(
            df.columns.tolist()
        )


        # =====================================================================
        # First Five Rows
        # =====================================================================

        print(
            "\nFirst Five Rows"
        )

        print(
            "-" * 70
        )

        print(
            df.head()
        )


        # =====================================================================
        # Dataset Information
        # =====================================================================

        print(
            "\nData Types"
        )

        print(
            "-" * 70
        )

        print(
            df.dtypes.head(20)
        )


        # =====================================================================
        # Missing Values
        # =====================================================================

        print(
            "\nMissing Values"
        )

        print(
            "-" * 70
        )

        print(
            df.isnull()
            .sum()
            .sort_values(
                ascending=False
            )
            .head(20)
        )


        # =====================================================================
        # Duplicate Rows
        # =====================================================================

        print(
            "\nDuplicate Rows"
        )

        print(
            "-" * 70
        )

        print(
            df.duplicated().sum()
        )


        # =====================================================================
        # Fraud Distribution
        # =====================================================================

        if "isFraud" in df.columns:

            print(
                "\nFraud Distribution"
            )

            print(
                "-" * 70
            )

            print(
                df["isFraud"]
                .value_counts()
            )


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def main():
    """
    Main function for testing the DataLoader.
    """

    try:

        # =====================================================================
        # Create DataLoader
        # =====================================================================

        loader = DataLoader(
            dataset_path="dataset"
        )


        # =====================================================================
        # Load, merge and save dataset
        # =====================================================================

        df = loader.load_data()


        # =====================================================================
        # Display information
        # =====================================================================

        loader.dataset_info(
            df
        )


        # =====================================================================
        # Success message
        # =====================================================================

        logger.info(
            "Dataset loaded and processed successfully."
        )

        logger.info(
            f"Processed file location : "
            f"{loader.processed_file}"
        )


    except Exception as error:

        logger.error(
            f"Error occurred : {error}"
        )


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    main()