import os
import time
import urllib.parse
from pathlib import Path
import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# 1. 鎖定專案根目錄下的 .env 檔案
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# 2. 依 load_to_mysql.py 的正確名稱讀取環境變數
API_KEY = os.getenv("REBRICKABLE_API_KEY")
DB_USER = os.getenv("MYSQL_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = os.getenv("MYSQL_DATABASE", "lego_db")

# 3. 轉義密碼並建立連線引擎
encoded_password = urllib.parse.quote_plus(DB_PASSWORD)
connection_url = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(connection_url)

BASE_URL = "https://rebrickable.com/api/v3/lego/sets"

def get_set_image_url(set_num: str) -> str | None:
    """透過 Rebrickable API 取得指定盒組編號的高解析度圖片網址"""
    if not API_KEY:
        raise ValueError("未在 .env 中找到 REBRICKABLE_API_KEY，請確認環境設定。")

    headers = {
        "Authorization": f"key {API_KEY}",
        "Accept": "application/json"
    }

    url = f"{BASE_URL}/{set_num}/"

    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return data.get("set_img_url")
        elif response.status_code == 429:
            print(f"[警告] 請求過於頻繁 (429)，等待 5 秒後重試: {set_num}")
            time.sleep(5)
            return get_set_image_url(set_num)
        elif response.status_code == 404:
            print(f"[找不到] 查無此盒組編號: {set_num}")
            return None
        else:
            print(f"[錯誤] API 請求失敗，狀態碼 {response.status_code}: {set_num}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"[網路例外] 連線發生錯誤 ({set_num}): {e}")
        return None

def enrich_key_sets():
    """挑選定價最高的前 30 款重點盒組，補齊 img_url 並存回 MySQL"""
    print("正在測試資料庫連線...")
    with engine.connect() as conn:
        conn.execute(text("SELECT 1;"))
    print("資料庫連線成功！開始挑選重點盒組...\n")

    # 挑選定價最高的前 30 款盒組進行圖片補齊
    query = """
    SELECT s.set_num, s.set_name, s.num_parts 
    FROM dim_sets s
    JOIN fact_prices p ON s.set_num = p.set_num
    ORDER BY p.retail_price DESC
    LIMIT 30;
    """
    
    with engine.begin() as conn:
        result = conn.execute(text(query)).fetchall()
        print(f"共鎖定 {len(result)} 款重點盒組準備進行圖片補齊...\n")

        update_stmt = text("""
            UPDATE dim_sets 
            SET img_url = :img_url 
            WHERE set_num = :set_num
        """)

        for row in result:
            set_num = row[0]
            set_name = row[1]
            print(f"正在抓取 [{set_num}] {set_name} 的圖片...")
            
            img_url = get_set_image_url(set_num)
            
            if img_url:
                conn.execute(update_stmt, {"img_url": img_url, "set_num": set_num})
                print(f" -> 成功更新圖片網址: {img_url}")
            else:
                print(f" -> 未取得圖片")
            
            # 遵守 API 頻率規範，每次請求間隔 0.5 秒
            time.sleep(0.5)

    print("\n重點盒組圖片補齊完成！第四階段全數達成。")

if __name__ == "__main__":
    enrich_key_sets()