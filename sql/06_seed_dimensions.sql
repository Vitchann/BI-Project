USE Olist_DW;
GO
SET XACT_ABORT ON;
BEGIN TRAN;
IF NOT EXISTS (SELECT 1 FROM dbo.DimDate WHERE DateKey=0) INSERT dbo.DimDate(DateKey) VALUES(0);
-- Broad initial date range; expand if source validation finds dates outside it.
SET LANGUAGE us_english;
SET DATEFIRST 1;
DECLARE @d date='20160101';
WHILE @d < '20200101'
BEGIN
 DECLARE @k int=CONVERT(int,CONVERT(char(8),@d,112));
 IF NOT EXISTS (SELECT 1 FROM dbo.DimDate WHERE DateKey=@k)
 INSERT dbo.DimDate VALUES(@k,@d,DAY(@d),MONTH(@d),DATENAME(month,@d),CONVERT(char(7),@d,120),DATEPART(quarter,@d),CONCAT(YEAR(@d),'-Q',DATEPART(quarter,@d)),YEAR(@d),DATEPART(weekday,@d),DATENAME(weekday,@d),IIF(DATEPART(weekday,@d)>5,1,0));
 SET @d=DATEADD(day,1,@d);
END;
IF NOT EXISTS (SELECT 1 FROM dbo.DimCustomer WHERE CustomerKey=0)
BEGIN
 SET IDENTITY_INSERT dbo.DimCustomer ON;
 INSERT dbo.DimCustomer(CustomerKey,CustomerID) VALUES(0,'unknown');
 SET IDENTITY_INSERT dbo.DimCustomer OFF;
END;
IF NOT EXISTS (SELECT 1 FROM dbo.DimProduct WHERE ProductKey=0)
BEGIN
 SET IDENTITY_INSERT dbo.DimProduct ON;
 INSERT dbo.DimProduct(ProductKey,ProductID) VALUES(0,'unknown');
 SET IDENTITY_INSERT dbo.DimProduct OFF;
END;
IF NOT EXISTS (SELECT 1 FROM dbo.DimSeller WHERE SellerKey=0)
BEGIN
 SET IDENTITY_INSERT dbo.DimSeller ON;
 INSERT dbo.DimSeller(SellerKey,SellerID) VALUES(0,'unknown');
 SET IDENTITY_INSERT dbo.DimSeller OFF;
END;
IF NOT EXISTS (SELECT 1 FROM dbo.DimOrderStatus WHERE StatusKey=0)
BEGIN
 SET IDENTITY_INSERT dbo.DimOrderStatus ON;
 INSERT dbo.DimOrderStatus(StatusKey,StatusName) VALUES(0,'unknown');
 SET IDENTITY_INSERT dbo.DimOrderStatus OFF;
END;
IF NOT EXISTS (SELECT 1 FROM dbo.DimPaymentType WHERE PaymentTypeKey=0)
BEGIN
 SET IDENTITY_INSERT dbo.DimPaymentType ON;
 INSERT dbo.DimPaymentType(PaymentTypeKey,PaymentType) VALUES(0,'unknown');
 SET IDENTITY_INSERT dbo.DimPaymentType OFF;
END;
COMMIT;
