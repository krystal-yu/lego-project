USE lego_db;

-- 1. 主題維度表 (dim_themes)
CREATE TABLE IF NOT EXISTS dim_themes (
    theme_id INT PRIMARY KEY,
    theme_name VARCHAR(100) NOT NULL,
    parent_id INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_id) REFERENCES dim_themes(theme_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. 盒組維度表 (dim_sets)
CREATE TABLE IF NOT EXISTS dim_sets (
    set_num VARCHAR(30) PRIMARY KEY,
    set_name VARCHAR(255) NOT NULL,
    release_year SMALLINT UNSIGNED NOT NULL,
    theme_id INT NOT NULL,
    num_parts INT UNSIGNED NOT NULL DEFAULT 0,
    img_url VARCHAR(500) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (theme_id) REFERENCES dim_themes(theme_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. 多國官方定價事實表 (fact_prices)
CREATE TABLE IF NOT EXISTS fact_prices (
    set_num VARCHAR(30) NOT NULL,
    currency_code VARCHAR(10) NOT NULL,
    retail_price DECIMAL(10, 2) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (set_num, currency_code),
    FOREIGN KEY (set_num) REFERENCES dim_sets(set_num) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. 規格與指標維度表 (dim_set_metrics)
CREATE TABLE IF NOT EXISTS dim_set_metrics (
    set_num VARCHAR(30) PRIMARY KEY,
    minifig_count SMALLINT UNSIGNED NULL DEFAULT 0,
    packaging_type VARCHAR(50) NULL,
    availability VARCHAR(50) NULL,
    us_ppp DECIMAL(8, 4) NULL COMMENT 'Price Per Part (USD)',
    FOREIGN KEY (set_num) REFERENCES dim_sets(set_num) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;