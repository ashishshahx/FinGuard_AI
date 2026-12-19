"""
Helper Utilities Module

This module contains common reusable utility functions
for the FinGuard AI platform.

Main responsibilities:
1. Set random seeds for reproducibility.
2. Check files and directories.
3. Create directories.
4. Save and load JSON files.
5. Convert PyTorch tensors to NumPy arrays.
6. Get device information.
7. Format execution time.
8. Display project information.

Project:
FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform
"""

from pathlib import Path
from typing import Any, Dict, Optional
import json
import random
import time

import numpy as np
import torch


# ============================================================
# 1. Set Random Seed
# ============================================================

def set_seed(seed: int = 42) -> None:
    """
    Set random seeds for reproducible results.

    Parameters
    ----------
    seed : int
        Random seed value.
    """

    random.seed(seed)

    np.random.seed(seed)

    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)

    # Make CUDA operations more reproducible
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

    print(f"Random seed set to: {seed}")


# ============================================================
# 2. Check File
# ============================================================

def check_file(
    file_path: str | Path,
    raise_error: bool = True,
) -> bool:
    """
    Check whether a file exists.

    Parameters
    ----------
    file_path : str or Path
        Path of the file.

    raise_error : bool
        If True, raise FileNotFoundError when missing.

    Returns
    -------
    bool
        True if file exists, otherwise False.
    """

    path = Path(file_path)

    if path.is_file():
        return True

    if raise_error:
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    return False


# ============================================================
# 3. Check Directory
# ============================================================

def check_directory(
    directory_path: str | Path,
    create: bool = False,
) -> bool:
    """
    Check whether a directory exists.

    Parameters
    ----------
    directory_path : str or Path
        Directory path.

    create : bool
        If True, create the directory if it does not exist.

    Returns
    -------
    bool
        True if directory exists or was created.
    """

    path = Path(directory_path)

    if path.is_dir():
        return True

    if create:
        path.mkdir(
            parents=True,
            exist_ok=True,
        )
        return True

    return False


# ============================================================
# 4. Create Directory
# ============================================================

def create_directory(
    directory_path: str | Path,
) -> Path:
    """
    Create a directory if it does not exist.

    Returns
    -------
    Path
        Created directory path.
    """

    path = Path(directory_path)

    path.mkdir(
        parents=True,
        exist_ok=True,
    )

    return path


# ============================================================
# 5. Save JSON
# ============================================================

def save_json(
    data: Dict[str, Any],
    file_path: str | Path,
) -> Path:
    """
    Save dictionary data as a JSON file.

    Parameters
    ----------
    data : dict
        Data to save.

    file_path : str or Path
        Output JSON path.
    """

    path = Path(file_path)

    # Make sure parent directory exists
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print(f"JSON saved: {path}")

    return path


# ============================================================
# 6. Load JSON
# ============================================================

def load_json(
    file_path: str | Path,
) -> Dict[str, Any]:
    """
    Load data from a JSON file.
    """

    path = Path(file_path)

    check_file(path)

    with open(
        path,
        "r",
        encoding="utf-8",
    ) as file:

        data = json.load(file)

    return data


# ============================================================
# 7. Tensor to NumPy
# ============================================================

def tensor_to_numpy(
    tensor: torch.Tensor,
) -> np.ndarray:
    """
    Convert a PyTorch tensor to a NumPy array.

    Automatically moves the tensor to CPU
    and removes gradient tracking.
    """

    if not isinstance(tensor, torch.Tensor):
        raise TypeError(
            "Input must be a PyTorch Tensor."
        )

    return (
        tensor.detach()
        .cpu()
        .numpy()
    )


# ============================================================
# 8. NumPy to Tensor
# ============================================================

def numpy_to_tensor(
    array: np.ndarray,
    dtype=torch.float32,
    device: Optional[torch.device] = None,
) -> torch.Tensor:
    """
    Convert NumPy array to PyTorch tensor.
    """

    if not isinstance(array, np.ndarray):
        array = np.asarray(array)

    tensor = torch.tensor(
        array,
        dtype=dtype,
    )

    if device is not None:
        tensor = tensor.to(device)

    return tensor


# ============================================================
# 9. Get Device
# ============================================================

def get_device() -> torch.device:
    """
    Return CUDA device if available,
    otherwise CPU.
    """

    if torch.cuda.is_available():
        return torch.device("cuda")

    return torch.device("cpu")


# ============================================================
# 10. Get Device Information
# ============================================================

def get_device_info() -> Dict[str, Any]:
    """
    Return information about the available
    PyTorch computing device.
    """

    device = get_device()

    info = {
        "device": str(device),
        "cuda_available": torch.cuda.is_available(),
    }

    if torch.cuda.is_available():

        info["gpu_name"] = (
            torch.cuda.get_device_name(0)
        )

        info["gpu_count"] = (
            torch.cuda.device_count()
        )

    else:

        info["gpu_name"] = None
        info["gpu_count"] = 0

    return info


# ============================================================
# 11. Format Time
# ============================================================

def format_time(
    seconds: float,
) -> str:
    """
    Convert seconds into a readable time format.

    Examples
    --------
    45 seconds -> 45.00 seconds
    90 seconds -> 1.50 minutes
    3700 seconds -> 1.03 hours
    """

    if seconds < 60:

        return f"{seconds:.2f} seconds"

    if seconds < 3600:

        minutes = seconds / 60

        return f"{minutes:.2f} minutes"

    hours = seconds / 3600

    return f"{hours:.2f} hours"


# ============================================================
# 12. Timer Class
# ============================================================

class Timer:
    """
    Simple timer for measuring execution time.

    Example
    -------
    timer = Timer()
    timer.start()

    # code

    elapsed = timer.stop()
    """

    def __init__(self):

        self.start_time = None
        self.end_time = None

    def start(self):
        """Start the timer."""

        self.start_time = time.perf_counter()
        self.end_time = None

        return self.start_time

    def stop(self) -> float:
        """Stop timer and return elapsed seconds."""

        if self.start_time is None:
            raise RuntimeError(
                "Timer has not been started."
            )

        self.end_time = time.perf_counter()

        return (
            self.end_time
            - self.start_time
        )

    def elapsed(self) -> float:
        """
        Return current elapsed time
        without stopping the timer.
        """

        if self.start_time is None:
            raise RuntimeError(
                "Timer has not been started."
            )

        current_time = time.perf_counter()

        return (
            current_time
            - self.start_time
        )


# ============================================================
# 13. Safe Percentage
# ============================================================

def safe_percentage(
    numerator: float,
    denominator: float,
) -> float:
    """
    Calculate percentage safely.

    Prevents division-by-zero errors.
    """

    if denominator == 0:
        return 0.0

    return (
        numerator / denominator
    ) * 100


# ============================================================
# 14. Get File Size
# ============================================================

def get_file_size(
    file_path: str | Path,
) -> str:
    """
    Return readable file size.
    """

    path = Path(file_path)

    check_file(path)

    size = path.stat().st_size

    if size < 1024:
        return f"{size} B"

    if size < 1024 ** 2:
        return f"{size / 1024:.2f} KB"

    if size < 1024 ** 3:
        return f"{size / (1024 ** 2):.2f} MB"

    return f"{size / (1024 ** 3):.2f} GB"


# ============================================================
# 15. Print Device Information
# ============================================================

def print_device_info():
    """
    Print available PyTorch device information.
    """

    info = get_device_info()

    print("=" * 50)
    print("DEVICE INFORMATION")
    print("=" * 50)

    print(
        f"Device          : "
        f"{info['device']}"
    )

    print(
        f"CUDA Available  : "
        f"{info['cuda_available']}"
    )

    print(
        f"GPU Count       : "
        f"{info['gpu_count']}"
    )

    print(
        f"GPU Name        : "
        f"{info['gpu_name']}"
    )

    print("=" * 50)


# ============================================================
# 16. Project Directory Summary
# ============================================================

def print_directory_summary(
    project_root: str | Path,
):
    """
    Print important project directories.
    """

    root = Path(project_root)

    directories = [
        "dataset",
        "preprocessing",
        "graph",
        "models",
        "explainability",
        "utils",
        "saved_models",
        "outputs",
        "assets",
        "streamlit_pages",
    ]

    print("=" * 60)
    print("PROJECT DIRECTORY SUMMARY")
    print("=" * 60)

    for directory in directories:

        path = root / directory

        status = (
            "Exists"
            if path.exists()
            else "Missing"
        )

        print(
            f"{directory:<20} : {status}"
        )

    print("=" * 60)


# ============================================================
# 17. Test
# ============================================================

def main():

    print("=" * 60)
    print("Testing utils/helper.py")
    print("=" * 60)

    # --------------------------------------------------------
    # Seed
    # --------------------------------------------------------

    set_seed(42)

    # --------------------------------------------------------
    # Device
    # --------------------------------------------------------

    print_device_info()

    # --------------------------------------------------------
    # Percentage
    # --------------------------------------------------------

    percentage = safe_percentage(
        25,
        100,
    )

    print(
        f"\nPercentage: {percentage:.2f}%"
    )

    # --------------------------------------------------------
    # Timer
    # --------------------------------------------------------

    timer = Timer()

    timer.start()

    time.sleep(1)

    elapsed = timer.stop()

    print(
        f"Execution time: "
        f"{format_time(elapsed)}"
    )

    # --------------------------------------------------------
    # NumPy / Tensor conversion
    # --------------------------------------------------------

    array = np.array(
        [1, 2, 3, 4, 5]
    )

    tensor = numpy_to_tensor(
        array
    )

    print(
        f"\nTensor: {tensor}"
    )

    converted_array = tensor_to_numpy(
        tensor
    )

    print(
        f"NumPy Array: "
        f"{converted_array}"
    )

    # --------------------------------------------------------
    # JSON
    # --------------------------------------------------------

    test_data = {
        "project": "FinGuard AI",
        "model": "GAT",
        "task": "Fraud Detection",
    }

    test_file = Path(
        "outputs/reports/helper_test.json"
    )

    save_json(
        test_data,
        test_file,
    )

    loaded_data = load_json(
        test_file
    )

    print(
        f"\nLoaded JSON: "
        f"{loaded_data}"
    )

    # --------------------------------------------------------
    # File size
    # --------------------------------------------------------

    print(
        f"JSON file size: "
        f"{get_file_size(test_file)}"
    )

    print(
        "\nhelper.py test completed successfully."
    )


if __name__ == "__main__":
    main()