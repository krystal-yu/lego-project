-- 建立或替換分析專用的 View
CREATE OR REPLACE VIEW v_lego_analysis AS
SELECT 
    s.set_num,
    s.set_name,
    s.release_year,
    s.num_parts,
    s.img_url,
    t.theme_name,
    p.retail_price,
    -- 計算每片零件定價 (PPP)
    ROUND(p.retail_price / s.num_parts, 4) AS ppp,
    -- 標記外部授權 IP (Is_Licensed)
    CASE 
        WHEN t.theme_name REGEXP 'Star Wars|Marvel|Super Heroes|Harry Potter|Disney|Batman|Minecraft|Jurassic|Lord of the Rings|Stranger Things|Speed Champions|Overwatch|Avatar|Sonic|Wicked|Zelda|Wednesday' 
        THEN 1 
        ELSE 0 
    END AS is_licensed,
    -- 文字標籤方便 Power BI 分類圖表使用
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