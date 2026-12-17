-- New course warehouse. Preserves any existing Olist_DW database.
USE master;
GO
IF DB_ID(N'Olist_DW_Course') IS NULL
    CREATE DATABASE Olist_DW_Course;
GO
USE Olist_DW_Course;
GO
SELECT DB_NAME() AS current_database;
