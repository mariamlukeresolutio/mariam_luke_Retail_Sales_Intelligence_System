from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


DATA_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "online_retail_II.csv.gz"
)


@st.cache_data(show_spinner="Loading transaction data...")
def load_sales_data() -> pd.DataFrame:
    """Load and clean the locally bundled, attributed UCI transaction extract."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. See the README for the data source."
        )

    data = pd.read_csv(
        DATA_PATH,
        compression="gzip",
        parse_dates=["InvoiceDate"],
        dtype={
            "InvoiceNo": "string",
            "StockCode": "string",
            "Description": "category",
            "Quantity": "int32",
            "UnitPrice": "float32",
            "CustomerID": "Int32",
            "Country": "category",
        },
    )

    required_columns = {
        "InvoiceNo",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "UnitPrice",
        "CustomerID",
        "Country",
    }
    missing_columns = required_columns.difference(data.columns)
    if missing_columns:
        raise ValueError(
            "The transaction dataset is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    valid_rows = (
        data["InvoiceNo"].notna()
        & ~data["InvoiceNo"].str.upper().str.startswith("C", na=False)
        & data["InvoiceDate"].notna()
        & data["Description"].notna()
        & data["Country"].notna()
        & (data["Quantity"] > 0)
        & (data["UnitPrice"] > 0)
    )
    data = data.loc[valid_rows].copy()
    data["Revenue"] = data["Quantity"].astype("float64") * data[
        "UnitPrice"
    ].astype("float64")

    if data.empty:
        raise ValueError("The transaction dataset has no valid purchase lines.")

    return data
