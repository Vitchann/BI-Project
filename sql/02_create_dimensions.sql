USE Olist_DW_Course;
GO

-- Natural keys only. SSIS loads these tables from PreparedData CSV.
CREATE TABLE dbo.DimCustomer (
    customer_id CHAR(32) NOT NULL,
    customer_unique_id CHAR(32) NOT NULL,
    customer_city NVARCHAR(100) NOT NULL,
    customer_state CHAR(2) NOT NULL,
    CONSTRAINT PK_DimCustomer PRIMARY KEY (customer_id)
);

CREATE TABLE dbo.DimProduct (
    product_id CHAR(32) NOT NULL,
    product_category_name NVARCHAR(100) NOT NULL,
    product_category_name_english NVARCHAR(100) NOT NULL,
    CONSTRAINT PK_DimProduct PRIMARY KEY (product_id)
);

CREATE TABLE dbo.DimSeller (
    seller_id CHAR(32) NOT NULL,
    seller_city NVARCHAR(100) NOT NULL,
    seller_state CHAR(2) NOT NULL,
    CONSTRAINT PK_DimSeller PRIMARY KEY (seller_id)
);

CREATE TABLE dbo.DimDate (
    order_date DATE NOT NULL,
    [year] SMALLINT NOT NULL,
    [month] TINYINT NOT NULL,
    year_month CHAR(7) NOT NULL,
    CONSTRAINT PK_DimDate PRIMARY KEY (order_date),
    CONSTRAINT CK_DimDate_Month CHECK ([month] BETWEEN 1 AND 12)
);

CREATE TABLE dbo.DimOrderStatus (
    order_status VARCHAR(20) NOT NULL,
    CONSTRAINT PK_DimOrderStatus PRIMARY KEY (order_status)
);
GO
