USE Olist_DW;
GO
IF OBJECT_ID('dbo.RefGeography','U') IS NULL
CREATE TABLE dbo.RefGeography (ZIPCode char(5) PRIMARY KEY, City nvarchar(150), State char(2), Latitude decimal(10,7), Longitude decimal(10,7));
GO
