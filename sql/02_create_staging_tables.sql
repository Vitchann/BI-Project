USE Olist_Staging;
GO
IF OBJECT_ID('dbo.StgCustomers','U') IS NULL
CREATE TABLE dbo.StgCustomers (
    customer_id varchar(32) NOT NULL,
    customer_unique_id varchar(32) NOT NULL,
    customer_zip_code_prefix varchar(5),
    customer_city nvarchar(150),
    customer_state char(2),
    PRIMARY KEY (customer_id)
);
GO
IF OBJECT_ID('dbo.StgGeolocation','U') IS NULL
CREATE TABLE dbo.StgGeolocation (
    geolocation_zip_code_prefix varchar(5) NOT NULL,
    geolocation_lat decimal(10,7),
    geolocation_lng decimal(10,7),
    geolocation_city nvarchar(150),
    geolocation_state char(2),
    PRIMARY KEY (geolocation_zip_code_prefix)
);
GO
IF OBJECT_ID('dbo.StgOrderItems','U') IS NULL
CREATE TABLE dbo.StgOrderItems (
    order_id varchar(32) NOT NULL,
    order_item_id int NOT NULL,
    product_id varchar(32) NOT NULL,
    seller_id varchar(32) NOT NULL,
    shipping_limit_date datetime2(0),
    price decimal(18,2) NOT NULL,
    freight_value decimal(18,2) NOT NULL,
    PRIMARY KEY (order_id,order_item_id)
);
GO
IF OBJECT_ID('dbo.StgOrderPayments','U') IS NULL
CREATE TABLE dbo.StgOrderPayments (
    order_id varchar(32) NOT NULL,
    payment_sequential int NOT NULL,
    payment_type varchar(30) NOT NULL,
    payment_installments int,
    payment_value decimal(18,2) NOT NULL,
    PRIMARY KEY (order_id,payment_sequential)
);
GO
IF OBJECT_ID('dbo.StgOrderReviews','U') IS NULL
CREATE TABLE dbo.StgOrderReviews (
    review_id varchar(32) NOT NULL,
    order_id varchar(32) NOT NULL,
    review_score int NOT NULL,
    review_comment_title nvarchar(max),
    review_comment_message nvarchar(max),
    review_creation_date datetime2(0),
    review_answer_timestamp datetime2(0),
    PRIMARY KEY (review_id,order_id)
);
GO
IF OBJECT_ID('dbo.StgOrders','U') IS NULL
CREATE TABLE dbo.StgOrders (
    order_id varchar(32) NOT NULL,
    customer_id varchar(32) NOT NULL,
    order_status varchar(30) NOT NULL,
    order_purchase_timestamp datetime2(0) NOT NULL,
    order_approved_at datetime2(0),
    order_delivered_carrier_date datetime2(0),
    order_delivered_customer_date datetime2(0),
    order_estimated_delivery_date datetime2(0),
    PRIMARY KEY (order_id)
);
GO
IF OBJECT_ID('dbo.StgProducts','U') IS NULL
CREATE TABLE dbo.StgProducts (
    product_id varchar(32) NOT NULL,
    product_category_name nvarchar(150),
    product_name_lenght int,
    product_description_lenght int,
    product_photos_qty int,
    product_weight_g decimal(12,3),
    product_length_cm decimal(12,3),
    product_height_cm decimal(12,3),
    product_width_cm decimal(12,3),
    PRIMARY KEY (product_id)
);
GO
IF OBJECT_ID('dbo.StgSellers','U') IS NULL
CREATE TABLE dbo.StgSellers (
    seller_id varchar(32) NOT NULL,
    seller_zip_code_prefix varchar(5),
    seller_city nvarchar(150),
    seller_state char(2),
    PRIMARY KEY (seller_id)
);
GO
IF OBJECT_ID('dbo.StgCategoryTranslation','U') IS NULL
CREATE TABLE dbo.StgCategoryTranslation (
    product_category_name nvarchar(150) NOT NULL,
    product_category_name_english nvarchar(150),
    PRIMARY KEY (product_category_name)
);
GO

-- Package 03 writes validated fact rows to these staging load tables before
-- publishing them to Olist_DW inside separate fact transactions.
IF OBJECT_ID('dbo.Load_FactSales','U') IS NULL
CREATE TABLE dbo.Load_FactSales (
    OrderID varchar(32) NOT NULL,
    OrderItemID int NOT NULL,
    PurchaseDateKey int NOT NULL,
    CustomerKey int NOT NULL,
    ProductKey int NOT NULL,
    SellerKey int NOT NULL,
    StatusKey int NOT NULL,
    Price decimal(18,2) NOT NULL,
    FreightValue decimal(18,2) NOT NULL,
    Quantity int NOT NULL,
    CONSTRAINT PK_Load_FactSales PRIMARY KEY (OrderID, OrderItemID)
);
GO
IF OBJECT_ID('dbo.Load_FactOrder','U') IS NULL
CREATE TABLE dbo.Load_FactOrder (
    OrderID varchar(32) NOT NULL,
    CustomerKey int NOT NULL,
    StatusKey int NOT NULL,
    PurchaseDateKey int NOT NULL,
    ApprovedDateKey int NOT NULL,
    CarrierDateKey int NOT NULL,
    DeliveredDateKey int NOT NULL,
    EstimatedDateKey int NOT NULL,
    ProductValue decimal(18,2) NOT NULL,
    FreightValue decimal(18,2) NOT NULL,
    DeliveryDays decimal(12,4) NULL,
    DelayDays int NULL,
    IsLate bit NULL,
    IsDeliveryEligible bit NOT NULL,
    OrderCount int NOT NULL,
    CONSTRAINT PK_Load_FactOrder PRIMARY KEY (OrderID)
);
GO
IF OBJECT_ID('dbo.Load_FactPayment','U') IS NULL
CREATE TABLE dbo.Load_FactPayment (
    OrderID varchar(32) NOT NULL,
    PaymentSequential int NOT NULL,
    PurchaseDateKey int NOT NULL,
    CustomerKey int NOT NULL,
    PaymentTypeKey int NOT NULL,
    PaymentInstallments int NULL,
    PaymentValue decimal(18,2) NOT NULL,
    PaymentCount int NOT NULL,
    CONSTRAINT PK_Load_FactPayment PRIMARY KEY (OrderID, PaymentSequential)
);
GO
IF OBJECT_ID('dbo.Load_FactReview','U') IS NULL
CREATE TABLE dbo.Load_FactReview (
    ReviewID varchar(32) NOT NULL,
    OrderID varchar(32) NOT NULL,
    CustomerKey int NOT NULL,
    PurchaseDateKey int NOT NULL,
    ReviewDateKey int NOT NULL,
    ReviewScore int NOT NULL,
    ReviewCount int NOT NULL,
    IsPositive bit NOT NULL,
    IsNegative bit NOT NULL,
    CONSTRAINT PK_Load_FactReview PRIMARY KEY (ReviewID, OrderID)
);
GO
