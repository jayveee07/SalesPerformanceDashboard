-- Populate Date Dimension (2018-01-01 to 2027-12-31)
DO $$
DECLARE
    StartDate DATE := '2018-01-01';
    EndDate   DATE := '2027-12-31';
    CurrentDate DATE;
BEGIN
    CurrentDate := StartDate;
    WHILE CurrentDate <= EndDate LOOP
        INSERT INTO Dim_Date (
            DateKey, FullDate, Year, Quarter, QuarterName,
            Month, MonthName, MonthShortName,
            Day, DayOfWeek, DayName, IsWeekend
        )
        VALUES (
            CAST(TO_CHAR(CurrentDate, 'YYYYMMDD') AS INTEGER),
            CurrentDate,
            EXTRACT(YEAR FROM CurrentDate)::INTEGER,
            EXTRACT(QUARTER FROM CurrentDate)::INTEGER,
            'Q' || EXTRACT(QUARTER FROM CurrentDate)::TEXT,
            EXTRACT(MONTH FROM CurrentDate)::INTEGER,
            TO_CHAR(CurrentDate, 'Month'),
            TO_CHAR(CurrentDate, 'Mon'),
            EXTRACT(DAY FROM CurrentDate)::INTEGER,
            EXTRACT(DOW FROM CurrentDate)::INTEGER,
            TO_CHAR(CurrentDate, 'Day'),
            CASE WHEN EXTRACT(DOW FROM CurrentDate) IN (0, 6) THEN TRUE ELSE FALSE END
        );
        CurrentDate := CurrentDate + INTERVAL '1 day';
    END LOOP;
END $$;
