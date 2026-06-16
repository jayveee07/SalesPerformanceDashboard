-- Populate Date Dimension (2018-01-01 to 2027-12-31)
DECLARE @StartDate DATE = '2018-01-01'
DECLARE @EndDate   DATE = '2027-12-31'
DECLARE @CurrentDate DATE = @StartDate

WHILE @CurrentDate <= @EndDate
BEGIN
    INSERT INTO Dim_Date (
        DateKey, FullDate, Year, Quarter, QuarterName,
        Month, MonthName, MonthShortName,
        Day, DayOfWeek, DayName, IsWeekend
    )
    VALUES (
        CONVERT(INT, FORMAT(@CurrentDate, 'yyyyMMdd')),
        @CurrentDate,
        YEAR(@CurrentDate),
        DATEPART(QUARTER, @CurrentDate),
        'Q' + CAST(DATEPART(QUARTER, @CurrentDate) AS CHAR(1)),
        MONTH(@CurrentDate),
        DATENAME(MONTH, @CurrentDate),
        LEFT(DATENAME(MONTH, @CurrentDate), 3),
        DAY(@CurrentDate),
        DATEPART(WEEKDAY, @CurrentDate),
        DATENAME(WEEKDAY, @CurrentDate),
        CASE WHEN DATEPART(WEEKDAY, @CurrentDate) IN (1, 7) THEN 1 ELSE 0 END
    )

    SET @CurrentDate = DATEADD(DAY, 1, @CurrentDate)
END
