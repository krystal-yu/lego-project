# lego-project

# LEGO Pricing & IP Premium Analysis Dashboard
> 以 Rebrickable 與 Brickset 雙來源資料，結合 MySQL 關聯式資料庫與 Power BI 建構的樂高定價策略與授權溢價商業智慧儀表板。

---

## 📌 專案簡介 (Project Overview)
本專案旨在透過資料分析解構樂高（LEGO）盒組的官方定價邏輯。探討官方定價是否純粹由零件數量決定，並深入量化分析迪士尼（Disney）、星際大戰（Star Wars）等外部授權 IP 對每片積木單價（Price Per Piece, PPP）帶來的溢價效應，最終提供收藏家與消費者的選品決策支援。

---

## 🏗️ 系統架構與資料流程 (Pipeline Architecture)

1. **多源資料擷取與整合 (Data Sourcing)**：
   - **Rebrickable API / Datasets**：獲取精確零件數量（`num_parts`）、積木階層結構與高解析商品展示圖（`img_url`）。
   - **Brickset 資料庫**：補足官方美金歷史定價（`retail_price`）、人偶數量（`minifig_count`）、包裝型態（`packaging_type`）與發售通路狀態（`availability`）。

2. **資料庫設計與建模 (MySQL)**：
   - 以盒組編號 `set_num` 作為跨來源主鍵（Primary Key）進行實體對齊與清理。
   - **維度表 (Dimension Tables)**：`dim_sets`、`dim_themes`。
   - **事實表 (Fact Table)**：`fact_prices`。
   - **分析檢視表 (View)**：建立 `v_lego_analysis`，統一計算每片單價 $\text{PPP} = \frac{\text{retail\\_price}}{\text{num\\_parts}}$，並定義授權分類標籤 `license_type`（Licensed vs. Original）。

3. **商業智慧視覺化 (Power BI)**：
   - 設計 3 頁互動式商業分析儀表板，解決巨量圖片自適應展示與多維度聯動交叉篩選。

---

## 📊 儀表板架構 (Dashboard Breakdown)

### 頁面 1：市場全貌與定價基準 (Market Overview)
- **核心指標**：納入分析 14,208 組盒組、419 個主題，全市場平均定價 $69.58 美元，平均 PPP 為 $0.15 美元。
- **零件規模 vs 定價分佈**：散佈圖呈現高度線性正相關，形成全市場的定價基準線；少數旗艦盒組（破萬零件）拉開高端市場級距。
- **歷年發行量趨勢**：折線圖展示 2000 年後發行量大幅增長，反映成年玩家（AFOL）市場擴張策略。
- **高價主題排行**：平均定價最高的主題集中於 UCS（終極收藏家系列）與模組建築等成人產線。

### 頁面 2：授權 IP 溢價與選品分析 (IP Premium Analysis)
- **授權溢價量化**：授權系列平均 PPP 為 **$0.125**，高於原創系列的 **$0.119**，驗證品牌權利金轉嫁於單位零件售價。
- **高 PPP 異常主題成因**：鐵道（Trains）、幼兒系列與特定授權線之高 PPP，源自大量「大體積客製開模零件」（如軌道、整尊公仔），而非單純積木堆疊。

### 頁面 3：重點盒組動態檢視 (Set Deep-Dive)
- **即時搜尋與切片**：支援盒組名稱下拉搜尋與全頁即時聯動。
- **商品大圖展示**：突破表格限制，大尺寸置中自適應展示盒組實體圖。
- **核心規格卡片**：官方定價（USD）、千分位總零件數、每片單價（PPP）、系列類別。

---

## 💡 關鍵商業洞察 (Key Insights)
1. **純拼砌玩家選品**：原創模組建築與創意系列具備最佳拼砌性價比（每片 PPP 約 $0.07 ~ $0.09）。
2. **IP 收藏策略**：建議以 $\text{PPP} \le 0.10$ 作為評估授權盒組是否具備高 CP 值的基準門檻（如 Star Wars 標誌盒組 PPP 僅 0.09）。

---

## 🛠️ 使用技術 (Tech Stack)
- **Database / ETL**：MySQL, SQL (DDL, DML, View Optimization)
- **BI & Visualization**：Power BI Desktop (Data Modeling, DAX, Custom Visual Formatting)
- **Data Sources**：Rebrickable API, Brickset Database
- **Version Control**：Git / GitHub

---

## 📁 專案目錄結構 (Directory Structure)
```plaintext
├── data/                  # 原始資料字典或 SQL dump 檔
├── sql/
│   ├── create_tables.sql  # 維度表與事實表建置語法
│   └── create_views.sql   # v_lego_analysis View 建立腳本
├── pbi/
│   └── lego_analysis.pbix # Power BI 報表檔案
├── screenshots/           # 儀表板各頁截圖 (Page 1~3)
└── README.md
