import os
import urllib.parse
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# 讀取 .env
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

DB_USER = os.getenv("MYSQL_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = os.getenv("MYSQL_DATABASE", "lego_db")

encoded_password = urllib.parse.quote_plus(DB_PASSWORD)
connection_url = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(connection_url)

sql_create_view = """
CREATE OR REPLACE VIEW v_lego_analysis AS
SELECT 
    s.set_num,
    s.set_name,
    s.release_year,
    s.num_parts,
    s.img_url,
    t.theme_name,
    p.retail_price,
    ROUND(p.retail_price / s.num_parts, 4) AS ppp,
    CASE 
        WHEN t.theme_name REGEXP 'Star Wars|Marvel|Super Heroes|Harry Potter|Disney|Batman|Minecraft|Jurassic|Lord of the Rings|Stranger Things|Speed Champions|Overwatch|Avatar|Sonic|Wicked|Zelda|Wednesday' 
        THEN 1 
        ELSE 0 
    END AS is_licensed,
    CASE 
        WHEN t.theme_name REGEXP 'Star Wars|Marvel|Super Heroes|Harry Potter|Disney|Batman|Minecraft|Jurassic|Lord of the Rings|Stranger Things|Speed Champions|Overwatch|Avatar|Sonic|Wicked|Zelda|Wednesday' 
        THEN 'Licensed (授權系列)' 
        ELSE 'Original (原創系列)' 
    END AS license_type
FROM dim_sets s
JOIN dim_themes t ON s.theme_id = t.theme_id
JOIN fact_prices p ON s.set_num = p.set_num
WHERE p.retail_price IS NOT NULL 
  AND s.num_parts > 0;
"""

def main():
    print("正在建立第五階段分析 View (v_lego_analysis)...")
    with engine.begin() as conn:
        conn.execute(text(sql_create_view))
        # 驗證筆數與前 3 筆結果
        result = conn.execute(text("SELECT set_name, retail_price, ppp, license_type FROM v_lego_analysis LIMIT 3;")).fetchall()
        print("成功建立 View！資料預覽：")
        for row in result:
            print(f" - {row[0]}: ${row[1]} (PPP: ${row[2]}) -> {row[3]}")
    print("\n第五階段：指標運算與寬表產出全數達成！")

if __name__ == "__main__":
    main()