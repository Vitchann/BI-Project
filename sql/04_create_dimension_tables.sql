USE Olist_DW;
GO
IF OBJECT_ID('dbo.DimDate','U') IS NULL
CREATE TABLE dbo.DimDate (
    DateKey int PRIMARY KEY,
    FullDate date UNIQUE,
    [Day] tinyint,
    [Month] tinyint,
    MonthName varchar(12),
    YearMonth char(7),
    [Quarter] tinyint,
    YearQuarter char(7),
    [Year] smallint,
    DayOfWeek tinyint,
    DayName varchar(12),
    IsWeekend bit
);
GO
IF OBJECT_ID('dbo.DimCustomer','U') IS NULL
CREATE TABLE dbo.DimCustomer (
    CustomerKey int IDENTITY PRIMARY KEY,
    CustomerID varchar(32) NOT NULL UNIQUE,
    CustomerUniqueID varchar(32),
    ZIPCode char(5),
    City nvarchar(150),
    State char(2),
    Latitude decimal(10,7),
    Longitude decimal(10,7)
);
GO
IF OBJECT_ID('dbo.DimProduct','U') IS NULL
CREATE TABLE dbo.DimProduct (
    ProductKey int IDENTITY PRIMARY KEY,
    ProductID varchar(32) NOT NULL UNIQUE,
    CategoryName nvarchar(150),
    CategoryNameEnglish nvarchar(150),
    NameLength int,
    DescriptionLength int,
    PhotosQuantity int,
    WeightGrams decimal(12,3),
    LengthCM decimal(12,3),
    HeightCM decimal(12,3),
    WidthCM decimal(12,3)
);
GO
IF OBJECT_ID('dbo.DimSeller','U') IS NULL
CREATE TABLE dbo.DimSeller (
    SellerKey int IDENTITY PRIMARY KEY,
    SellerID varchar(32) NOT NULL UNIQUE,
    ZIPCode char(5),
    City nvarchar(150),
    State char(2),
    Latitude decimal(10,7),
    Longitude decimal(10,7)
);
GO
IF OBJECT_ID('dbo.DimOrderStatus','U') IS NULL
CREATE TABLE dbo.DimOrderStatus (
    StatusKey int IDENTITY PRIMARY KEY,
    StatusName varchar(30) NOT NULL UNIQUE
);
GO
IF OBJECT_ID('dbo.DimPaymentType','U') IS NULL
CREATE TABLE dbo.DimPaymentType (
    PaymentTypeKey int IDENTITY PRIMARY KEY,
    PaymentType varchar(30) NOT NULL UNIQUE
);
GO
