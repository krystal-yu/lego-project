import os
import urllib.parse  # 載入處理 URL 網址解析的模組，為了處理密碼中的特殊符號。
import pandas as pd
from dotenv import load_dotenv  # 從 dotenv 套件中引入 load_dotenv 函式，用來讀取 .env 檔。
from sqlalchemy import create_engine, text  # 從 SQLAlchemy 引入建立連線引擎與執行純 SQL 語法的工具。

# 1. 讀取 .env 環境變數
load_dotenv()

DB_USER = os.getenv("MYSQL_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = os.getenv("MYSQL_DATABASE", "lego_db")

# 對密碼進行 URL 編碼避免特殊符號錯誤
encoded_password = urllib.parse.quote_plus(DB_PASSWORD)

# 建立連線引擎
connection_url = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(connection_url)

print("正在測試資料庫連線...")
with engine.connect() as conn:
    conn.execute(text("SELECT 1;"))
print("資料庫連線成功！開始準備寫入資料...\n")

# 清理舊資料（依關聯反向清空避免外鍵衝突）
with engine.begin() as conn:  # 開啟一個具備 Transaction (交易機制) 的連線，確保出錯時能 Rollback 復原。
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
    conn.execute(text("TRUNCATE TABLE fact_prices;"))
    conn.execute(text("TRUNCATE TABLE dim_sets;"))
    conn.execute(text("TRUNCATE TABLE dim_themes;"))
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
print("已初始化資料表狀態。\n")

# 2. 匯入 dim_themes
print("--- [1/3] 正在匯入 dim_themes ---")
df_themes = pd.read_csv("data_raw/themes.csv")
df_themes = df_themes.rename(columns={"id": "theme_id", "name": "theme_name"})
# 將 parent_id 的缺值轉為 None (SQL NULL)
df_themes["parent_id"] = df_themes["parent_id"].apply(lambda x: None if pd.isna(x) else int(x))

with engine.begin() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
    df_themes[["theme_id", "theme_name", "parent_id"]].to_sql(
        name="dim_themes",
        con=conn,
        if_exists="append",
        index=False,
        chunksize=1000
    )
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
print(f"dim_themes 匯入成功！共 {len(df_themes)} 筆主題資料。\n")

# 3. 匯入 dim_sets (排除零件數 < 20 與 6 位數贈品)
print("--- [2/3] 正在匯入 dim_sets ---")
df_sets = pd.read_csv("data_raw/sets.csv")
# 將 year 改為 release_year，並將 name 改為 set_name
df_sets = df_sets.rename(columns={"year": "release_year", "name": "set_name"})

# 套用清洗條件
df_sets_clean = df_sets[df_sets["num_parts"] >= 20].copy()
df_sets_clean = df_sets_clean[~df_sets_clean["set_num"].str.match(r"^\d{6}-\d+$")]

df_sets_clean[["set_num", "set_name", "release_year", "theme_id", "num_parts", "img_url"]].to_sql(
    name="dim_sets",
    con=engine,
    if_exists="append",
    index=False,
    chunksize=1000
)
print(f"dim_sets 匯入成功！共 {len(df_sets_clean)} 筆盒組資料。\n")

# 4. 匯入 fact_prices
print("--- [3/3] 正在匯入 fact_prices ---")
df_prices = pd.read_csv("data_raw/prices.csv", encoding="utf-8-sig")

# 針對你的 CSV 結構：將 retail_price_usd 改名為 retail_price，並手動新增 currency_code 欄位
if "retail_price_usd" in df_prices.columns:
    df_prices = df_prices.rename(columns={"retail_price_usd": "retail_price"})
    df_prices["currency_code"] = "USD"

# 確保只保留存在於 dim_sets 的有效盒組編號
valid_sets = set(df_sets_clean["set_num"])
df_prices_clean = df_prices[df_prices["set_num"].isin(valid_sets)].copy()

# 排除定價為空值的資料
df_prices_clean = df_prices_clean.dropna(subset=["retail_price"])

# 去除重複複合鍵
df_prices_clean = df_prices_clean.drop_duplicates(subset=["set_num", "currency_code"])

df_prices_clean[["set_num", "currency_code", "retail_price"]].to_sql(
    name="fact_prices",
    con=engine,
    if_exists="append",
    index=False,
    chunksize=1000
)
print(f"fact_prices 匯入成功！共 {len(df_prices_clean)} 筆定價資料。\n")

print("全部資料已順利寫入 MySQL 資料庫！")