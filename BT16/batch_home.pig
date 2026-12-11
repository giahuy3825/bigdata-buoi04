-- Multi-query Pig script for Buoi 04 Phan II (BT16-BT19, BT21-BT24) on 10 years (1987-1996)
dataset_raw = LOAD '/dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv'
    USING PigStorage(',') AS (
        Year:chararray, Month:chararray, DayofMonth:chararray, DayOfWeek:chararray,
        DepTime:chararray, CRSDepTime:chararray, ArrTime:chararray, CRSArrTime:chararray,
        UniqueCarrier:chararray, FlightNum:chararray, TailNum:chararray,
        ActualElapsedTime:chararray, CRSElapsedTime:chararray, AirTime:chararray,
        ArrDelay:int, DepDelay:int, Origin:chararray, Dest:chararray,
        Distance:chararray, TaxiIn:chararray, TaxiOut:chararray,
        Cancelled:chararray, CancellationCode:chararray, Diverted:chararray,
        CarrierDelay:chararray, WeatherDelay:int, NASDelay:chararray,
        SecurityDelay:chararray, LateAircraftDelay:chararray
    );

dataset = FILTER dataset_raw BY Year != 'Year';
valid = FILTER dataset BY (ArrDelay IS NOT NULL) AND (DepDelay IS NOT NULL);

-- BT16: Tong ArrDelay duong theo nam (1987-1996)
arr_pos = FOREACH (FILTER dataset BY ArrDelay IS NOT NULL AND ArrDelay > 0) GENERATE Year, ArrDelay;
g_arr_pos_y = GROUP arr_pos BY Year;
bt16_res = FOREACH g_arr_pos_y GENERATE group AS Year, SUM(arr_pos.ArrDelay) AS TotalArrDelayMin, COUNT_STAR(arr_pos) AS NLateFlights;
bt16_ord = ORDER bt16_res BY Year ASC;
STORE bt16_ord INTO '/user/hadoopuser/bt16_arr_delay_year' USING PigStorage(',');

-- BT17: Ty le huy chuyen theo thang (1-12)
m_canc = FOREACH dataset GENERATE (int)Month AS Month, (Cancelled == '1' ? 1L : 0L) AS IsCanc;
g_m_canc = GROUP m_canc BY Month;
bt17_res = FOREACH g_m_canc GENERATE group AS Month, COUNT_STAR(m_canc) AS TotalFlights, SUM(m_canc.IsCanc) AS CancelledFlights,
           ROUND_TO(100.0 * SUM(m_canc.IsCanc) / COUNT_STAR(m_canc), 3) AS CancelPct;
bt17_ord = ORDER bt17_res BY Month ASC;
STORE bt17_ord INTO '/user/hadoopuser/bt17_cancel_rate_month' USING PigStorage(',');

-- BT18: 10 san bay den (Dest) dong nhat
d_proj = FOREACH dataset GENERATE Dest;
g_dest = GROUP d_proj BY Dest;
dest_cnt = FOREACH g_dest GENERATE group AS Dest, COUNT_STAR(d_proj) AS NFlights;
dest_ord = ORDER dest_cnt BY NFlights DESC;
bt18_top10 = LIMIT dest_ord 10;
STORE bt18_top10 INTO '/user/hadoopuser/bt18_top10_dest' USING PigStorage(',');

-- BT19: DepDelay trung binh theo gio khoi hanh du kien (0-23)
dep_hr_raw = FOREACH dataset GENERATE ((int)CRSDepTime / 100) AS Hour, DepDelay;
dep_hr_ok = FILTER dep_hr_raw BY (Hour IS NOT NULL) AND (Hour >= 0) AND (Hour <= 23) AND (DepDelay IS NOT NULL);
g_hr = GROUP dep_hr_ok BY Hour;
bt19_res = FOREACH g_hr GENERATE group AS Hour, ROUND_TO(AVG(dep_hr_ok.DepDelay), 2) AS AvgDepDelay, COUNT_STAR(dep_hr_ok) AS NFlights;
bt19_ord = ORDER bt19_res BY Hour ASC;
STORE bt19_ord INTO '/user/hadoopuser/bt19_dep_delay_hour' USING PigStorage(',');

-- BT21: San bay xuat phat (Origin) co ArrDelay TB cao nhat cua moi hang
co_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, Origin, ArrDelay;
g_co = GROUP co_raw BY (Carrier, Origin);
co_avg = FOREACH g_co GENERATE group.Carrier AS Carrier, group.Origin AS Origin,
         ROUND_TO(AVG(co_raw.ArrDelay), 2) AS AvgArrDelay, COUNT_STAR(co_raw) AS NFlights;
co_min = FILTER co_avg BY NFlights >= 50;
g_co_c = GROUP co_min BY Carrier;
bt21_res = FOREACH g_co_c {
    s = ORDER co_min BY AvgArrDelay DESC;
    top1 = LIMIT s 1;
    GENERATE FLATTEN(top1) AS (Carrier, Origin, AvgArrDelay, NFlights);
};
bt21_ord = ORDER bt21_res BY AvgArrDelay DESC;
STORE bt21_ord INTO '/user/hadoopuser/bt21_worst_origin_per_carrier' USING PigStorage(',');

-- BT22: Xu huong ty le chuyen tre ArrDelay > 15 phut theo nam
not_canc = FILTER dataset BY (Cancelled != '1') AND (ArrDelay IS NOT NULL);
y_late15 = FOREACH not_canc GENERATE Year, (ArrDelay > 15 ? 1L : 0L) AS IsLate15;
g_y_l15 = GROUP y_late15 BY Year;
bt22_res = FOREACH g_y_l15 GENERATE group AS Year, COUNT_STAR(y_late15) AS ValidFlights, SUM(y_late15.IsLate15) AS Late15Flights,
           ROUND_TO(100.0 * SUM(y_late15.IsLate15) / COUNT_STAR(y_late15), 2) AS Late15Pct;
bt22_ord = ORDER bt22_res BY Year ASC;
STORE bt22_ord INTO '/user/hadoopuser/bt22_late15_trend_year' USING PigStorage(',');

-- BT23: Danh gia chat luong du lieu (NA/null vs thay bang 0)
na_flag = FOREACH dataset GENERATE Year,
          ((ArrDelay IS NULL OR DepDelay IS NULL) ? 1L : 0L) AS IsMissing,
          ArrDelay,
          (ArrDelay IS NULL ? 0 : ArrDelay) AS ArrDelayZero;
g_na_y = GROUP na_flag BY Year;
bt23_res = FOREACH g_na_y GENERATE group AS Year, COUNT_STAR(na_flag) AS TotalRows,
           SUM(na_flag.IsMissing) AS MissingRows,
           ROUND_TO(100.0 * SUM(na_flag.IsMissing) / COUNT_STAR(na_flag), 2) AS MissingPct,
           ROUND_TO(AVG(na_flag.ArrDelay), 3) AS AvgDropNull,
           ROUND_TO(AVG(na_flag.ArrDelayZero), 3) AS AvgFillZero;
bt23_ord = ORDER bt23_res BY Year ASC;
STORE bt23_ord INTO '/user/hadoopuser/bt23_data_quality' USING PigStorage(',');

-- BT24: Thong ke theo ngay (yyyy-mm-dd) - Top 10 dong nhat va Top 10 it nhat
dates = FOREACH dataset GENERATE CONCAT(Year, CONCAT('-', CONCAT(((int)Month < 10 ? CONCAT('0', Month) : Month),
        CONCAT('-', ((int)DayofMonth < 10 ? CONCAT('0', DayofMonth) : DayofMonth))))) AS FlightDate;
g_date = GROUP dates BY FlightDate;
date_cnt = FOREACH g_date GENERATE group AS FlightDate, COUNT_STAR(dates) AS NFlights;
date_desc = ORDER date_cnt BY NFlights DESC;
date_asc = ORDER date_cnt BY NFlights ASC;
bt24_top10 = LIMIT date_desc 10;
bt24_bot10 = LIMIT date_asc 10;
STORE bt24_top10 INTO '/user/hadoopuser/bt24_top10_days' USING PigStorage(',');
STORE bt24_bot10 INTO '/user/hadoopuser/bt24_bot10_days' USING PigStorage(',');
