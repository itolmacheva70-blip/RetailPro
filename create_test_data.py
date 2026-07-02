import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_sales_data(
    n_rows: int = 100_000,
    start_date: str = "2025-07-01",
    end_date: str = "2026-06-30",
    regions: list | None = None,
    categories: list | None = None,
    seed: int = 42,
) -> pd.DataFrame:
    if regions is None:
        regions = [
            "Москва",
            "Санкт-Петербург",
            "Новосибирск",
            "Екатеринбург",
            "Казань",
            "Краснодар",
        ]
    if categories is None:
        categories = [
            "Продукты питания",
            "Бытовая химия",
            "Товары для дома",
            "Косметика",
            "Напитки",
        ]

    rng = np.random.default_rng(seed)
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    total_days = (end - start).days

    # равномерные даты
    random_days = rng.integers(0, total_days + 1, size=n_rows)
    dates = start + pd.to_timedelta(random_days, unit="D")

    # сезонность: декабрь выше, февраль ниже
    month = dates.month
    seasonal_factor = np.ones(n_rows, dtype=float)
    seasonal_factor[month == 12] = 1.4
    seasonal_factor[month == 1] = 1.15
    seasonal_factor[month == 2] = 0.7
    seasonal_factor[month == 3] = 0.85

    # тренд: постепенный рост в течение года
    day_of_year = dates.dayofyear.to_numpy()
    trend_factor = 1.0 + 0.3 * (day_of_year / 365.0)

    base = rng.normal(loc=1500, scale=800, size=n_rows).astype(float)
    amounts = np.abs(base * seasonal_factor * trend_factor)
    amounts = np.clip(amounts, 100, 5000).round(2)

    df = pd.DataFrame({
        "дата_продажи": dates,
        "регион": rng.choice(regions, size=n_rows),
        "категория_товара": rng.choice(categories, size=n_rows, p=[0.35, 0.20, 0.18, 0.15, 0.12]),
        "сумма_транзакции": amounts,
    })

    # сортируем по дате
    df.sort_values("дата_продажи", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # дубликаты 1-2%
    n_dupes = int(n_rows * rng.uniform(0.01, 0.02))
    dupes = df.sample(n=n_dupes, replace=True, random_state=rng)
    df = pd.concat([df, dupes], ignore_index=True)

    # пропуски 2-3%
    n_missing = int(len(df) * rng.uniform(0.02, 0.03))
    missing_idx = rng.choice(df.index, size=n_missing, replace=False)
    df.loc[missing_idx, "сумма_транзакции"] = np.nan

    df.sort_values("дата_продажи", inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


if __name__ == "__main__":
    print("Генерация тестовых данных...")
    df = generate_sales_data()
    df.to_excel("sales_data.xlsx", index=False, engine="openpyxl")
    print(f"Создан файл sales_data.xlsx: {len(df):,} строк")
    print(f"Дубликатов внесено: ~{len(df) - 100_000}")
    print(f"Пропусков внесено: ~{df['сумма_транзакции'].isna().sum()}")
    print(f"Диапазон дат: {df['дата_продажи'].min().date()} — {df['дата_продажи'].max().date()}")
