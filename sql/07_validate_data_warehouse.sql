USE Olist_DW;
GO
-- Run AFTER staging and warehouse loads. Empty staging is not a successful load.
IF NOT EXISTS (SELECT 1 FROM Olist_Staging.dbo.StgOrders) THROW 50001,'Staging orders empty',1;
IF EXISTS (SELECT 1 FROM Olist_Staging.dbo.StgOrders WHERE order_purchase_timestamp < '20170701' OR order_purchase_timestamp >= '20180101') THROW 50002,'Purchase cohort mismatch',1;
SELECT 'Sales' AS FactName, (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrderItems) AS SourceRows, (SELECT COUNT_BIG(*) FROM dbo.FactSales) AS DWRows;
IF (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrderItems) <> (SELECT COUNT_BIG(*) FROM dbo.FactSales) THROW 50003,'Sales row count mismatch',1;
SELECT 'Order' AS FactName, (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrders) AS SourceRows, (SELECT COUNT_BIG(*) FROM dbo.FactOrder) AS DWRows;
IF (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrders) <> (SELECT COUNT_BIG(*) FROM dbo.FactOrder) THROW 50003,'Order row count mismatch',1;
SELECT 'Payment' AS FactName, (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrderPayments) AS SourceRows, (SELECT COUNT_BIG(*) FROM dbo.FactPayment) AS DWRows;
IF (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrderPayments) <> (SELECT COUNT_BIG(*) FROM dbo.FactPayment) THROW 50003,'Payment row count mismatch',1;
SELECT 'Review' AS FactName, (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrderReviews) AS SourceRows, (SELECT COUNT_BIG(*) FROM dbo.FactReview) AS DWRows;
IF (SELECT COUNT_BIG(*) FROM Olist_Staging.dbo.StgOrderReviews) <> (SELECT COUNT_BIG(*) FROM dbo.FactReview) THROW 50003,'Review row count mismatch',1;
IF (SELECT COALESCE(SUM(price),0) FROM Olist_Staging.dbo.StgOrderItems) <> (SELECT COALESCE(SUM(Price),0) FROM dbo.FactSales) THROW 50004,'Price mismatch',1;
IF (SELECT COALESCE(SUM(freight_value),0) FROM Olist_Staging.dbo.StgOrderItems) <> (SELECT COALESCE(SUM(FreightValue),0) FROM dbo.FactSales) THROW 50005,'Freight mismatch',1;
IF (SELECT COALESCE(SUM(payment_value),0) FROM Olist_Staging.dbo.StgOrderPayments) <> (SELECT COALESCE(SUM(PaymentValue),0) FROM dbo.FactPayment) THROW 50006,'Payment mismatch',1;
IF EXISTS (SELECT 1 FROM dbo.FactOrder o LEFT JOIN (SELECT OrderID,SUM(Price) p,SUM(FreightValue) f FROM dbo.FactSales GROUP BY OrderID) s ON o.OrderID=s.OrderID WHERE o.ProductValue<>COALESCE(s.p,0) OR o.FreightValue<>COALESCE(s.f,0)) THROW 50007,'Order aggregation mismatch',1;
IF EXISTS (SELECT 1 FROM dbo.FactSales WHERE CustomerKey=0 OR ProductKey=0 OR SellerKey=0 OR StatusKey=0 OR PurchaseDateKey=0) OR EXISTS (SELECT 1 FROM dbo.FactOrder WHERE CustomerKey=0 OR StatusKey=0 OR PurchaseDateKey=0) OR EXISTS (SELECT 1 FROM dbo.FactPayment WHERE CustomerKey=0 OR PaymentTypeKey=0 OR PurchaseDateKey=0) OR EXISTS (SELECT 1 FROM dbo.FactReview WHERE CustomerKey=0 OR PurchaseDateKey=0) THROW 50008,'Unexpected unknown key',1;
SELECT s.StatusName,COUNT_BIG(*) AS Orders FROM dbo.FactOrder o JOIN dbo.DimOrderStatus s ON o.StatusKey=s.StatusKey GROUP BY s.StatusName;
SELECT SUM(CASE WHEN s.StatusName='delivered' THEN f.Price ELSE 0 END) AS GMV FROM dbo.FactSales f JOIN dbo.DimOrderStatus s ON f.StatusKey=s.StatusKey;
SELECT IsDeliveryEligible,IsLate,COUNT_BIG(*) AS Orders FROM dbo.FactOrder GROUP BY IsDeliveryEligible,IsLate;
DBCC CHECKCONSTRAINTS WITH ALL_CONSTRAINTS;
