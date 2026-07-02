import pandas as pd


def load_and_clean_data(file_path: str) -> pd.DataFrame:
    df = pd.read_excel(file_path, engine="openpyxl")

    df["дата_продажи"] = pd.to_datetime(df["дата_продажи"], errors="coerce")

    df = df.dropna(subset=["дата_продажи"])
    df = df.drop_duplicates()

    if df["сумма_транзакции"].isna().any():
        fill_map = df.groupby(["регион", "категория_товара"])["сумма_транзакции"].transform("median")
        df["сумма_транзакции"] = df["сумма_транзакции"].fillna(fill_map)
        df["сумма_транзакции"] = df["сумма_транзакции"].fillna(df["сумма_транзакции"].median())

    df = df.sort_values("дата_продажи").reset_index(drop=True)

    return df
