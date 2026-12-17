USE Olist_DW_Course;
GO

-- Grain = one order item. No generated surrogate key.
CREATE TABLE dbo.FactSales (
    order_id CHAR(32) NOT NULL,
    order_item_id INT NOT NULL,
    customer_id CHAR(32) NOT NULL,
    product_id CHAR(32) NOT NULL,
    seller_id CHAR(32) NOT NULL,
    order_date DATE NOT NULL,
    order_status VARCHAR(20) NOT NULL,
    order_purchase_timestamp DATETIME2(0) NOT NULL,
    order_delivered_customer_date DATETIME2(0) NULL,
    order_estimated_delivery_date DATETIME2(0) NOT NULL,
    price DECIMAL(12,2) NOT NULL,
    freight_value DECIMAL(12,2) NOT NULL,
    delay_days INT NULL,
    delivery_outcome VARCHAR(20) NOT NULL,

    CONSTRAINT PK_FactSales PRIMARY KEY (order_id, order_item_id),
    CONSTRAINT FK_FactSales_Customer FOREIGN KEY (customer_id)
        REFERENCES dbo.DimCustomer(customer_id),
    CONSTRAINT FK_FactSales_Product FOREIGN KEY (product_id)
        REFERENCES dbo.DimProduct(product_id),
    CONSTRAINT FK_FactSales_Seller FOREIGN KEY (seller_id)
        REFERENCES dbo.DimSeller(seller_id),
    CONSTRAINT FK_FactSales_Date FOREIGN KEY (order_date)
        REFERENCES dbo.DimDate(order_date),
    CONSTRAINT FK_FactSales_Status FOREIGN KEY (order_status)
        REFERENCES dbo.DimOrderStatus(order_status),
    CONSTRAINT CK_FactSales_Outcome CHECK
        (delivery_outcome IN ('On time','Late','Not eligible'))
);
GO

-- Optional SSAS DSV named query (not a new physical table):
-- SELECT DISTINCT delivery_outcome FROM dbo.FactSales;
-- Use delivery_outcome as the natural dimension key for late delivery KPIs.
