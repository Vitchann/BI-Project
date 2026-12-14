USE Olist_DW;
GO
IF OBJECT_ID('dbo.FactSales','U') IS NULL
CREATE TABLE dbo.FactSales (
    SalesKey bigint IDENTITY PRIMARY KEY,
    OrderID varchar(32) NOT NULL,
    PurchaseDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    CustomerKey int NOT NULL REFERENCES dbo.DimCustomer(CustomerKey),
    OrderItemID int NOT NULL,
    ProductKey int NOT NULL REFERENCES dbo.DimProduct(ProductKey),
    SellerKey int NOT NULL REFERENCES dbo.DimSeller(SellerKey),
    StatusKey int NOT NULL REFERENCES dbo.DimOrderStatus(StatusKey),
    Price decimal(18,2) NOT NULL,
    FreightValue decimal(18,2) NOT NULL,
    Quantity int NOT NULL DEFAULT 1 CHECK (Quantity=1),
    UNIQUE(OrderID,OrderItemID)
);
GO
IF OBJECT_ID('dbo.FactOrder','U') IS NULL
CREATE TABLE dbo.FactOrder (
    OrderKey bigint IDENTITY PRIMARY KEY,
    OrderID varchar(32) NOT NULL,
    PurchaseDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    CustomerKey int NOT NULL REFERENCES dbo.DimCustomer(CustomerKey),
    StatusKey int NOT NULL REFERENCES dbo.DimOrderStatus(StatusKey),
    ApprovedDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    CarrierDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    DeliveredDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    EstimatedDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    ProductValue decimal(18,2) NOT NULL,
    FreightValue decimal(18,2) NOT NULL,
    DeliveryDays decimal(12,4),
    DelayDays decimal(12,4),
    IsLate bit,
    IsDeliveryEligible bit NOT NULL,
    OrderCount int NOT NULL DEFAULT 1 CHECK (OrderCount=1),
    UNIQUE(OrderID),
    CHECK ((IsDeliveryEligible=0 AND IsLate IS NULL AND DeliveryDays IS NULL AND DelayDays IS NULL) OR (IsDeliveryEligible=1 AND IsLate IS NOT NULL AND DeliveryDays IS NOT NULL AND DelayDays IS NOT NULL))
);
GO
IF OBJECT_ID('dbo.FactPayment','U') IS NULL
CREATE TABLE dbo.FactPayment (
    PaymentKey bigint IDENTITY PRIMARY KEY,
    OrderID varchar(32) NOT NULL,
    PurchaseDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    CustomerKey int NOT NULL REFERENCES dbo.DimCustomer(CustomerKey),
    PaymentSequential int NOT NULL,
    PaymentTypeKey int NOT NULL REFERENCES dbo.DimPaymentType(PaymentTypeKey),
    PaymentInstallments int,
    PaymentValue decimal(18,2) NOT NULL,
    PaymentCount int NOT NULL DEFAULT 1 CHECK (PaymentCount=1),
    UNIQUE(OrderID,PaymentSequential)
);
GO
IF OBJECT_ID('dbo.FactReview','U') IS NULL
CREATE TABLE dbo.FactReview (
    ReviewKey bigint IDENTITY PRIMARY KEY,
    OrderID varchar(32) NOT NULL,
    PurchaseDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    CustomerKey int NOT NULL REFERENCES dbo.DimCustomer(CustomerKey),
    ReviewID varchar(32) NOT NULL,
    ReviewDateKey int NOT NULL REFERENCES dbo.DimDate(DateKey),
    ReviewScore int NOT NULL CHECK (ReviewScore BETWEEN 1 AND 5),
    ReviewCount int NOT NULL DEFAULT 1 CHECK (ReviewCount=1),
    IsPositive bit NOT NULL,
    IsNegative bit NOT NULL,
    UNIQUE(ReviewID,OrderID)
);
GO
