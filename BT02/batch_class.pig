-- Multi-query Pig script for Buoi 04 Phan I (BT02-BT09, BT11-BT14 + Bai 3) on 10 years (1987-1996)
-- Uses algebraic pre-projection (0/1 flags + SUM/COUNT_STAR) for fast combiner execution & low reducer memory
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

-- BT02 + BT08 + BT12: Year-level algebraic stats (flights, diverted, cancellationCode non-empty)
y_proj = FOREACH dataset GENERATE Year,
         (Diverted == '1' ? 1L : 0L) AS IsDiv,
         ((CancellationCode IS NOT NULL AND CancellationCode != '' AND CancellationCode != 'NA') ? 1L : 0L) AS HasCode;
g_year = GROUP y_proj BY Year;
y_stats = FOREACH g_year GENERATE group AS Year, COUNT_STAR(y_proj) AS NFlights, SUM(y_proj.IsDiv) AS NDiverted, SUM(y_proj.HasCode) AS HasCancelCode;

q_year_sorted = ORDER (FOREACH y_stats GENERATE Year, NFlights) BY Year ASC;
STORE q_year_sorted INTO '/user/hadoopuser/q_year_count' USING PigStorage(',');

bt08_sorted = ORDER (FOREACH y_stats GENERATE Year, NDiverted) BY Year ASC;
STORE bt08_sorted INTO '/user/hadoopuser/bt08_diverted_year' USING PigStorage(',');

bt12_ord = ORDER (FOREACH y_stats GENERATE Year, NFlights, HasCancelCode) BY Year ASC;
STORE bt12_ord INTO '/user/hadoopuser/bt12_cancel_code_by_year' USING PigStorage(',');

-- BT03: So chuyen bi huy theo thang
canc = FILTER dataset BY Cancelled == '1';
canc_m = FOREACH canc GENERATE (int)Month AS Month;
g_canc_m = GROUP canc_m BY Month;
bt03_res = FOREACH g_canc_m GENERATE group AS Month, COUNT_STAR(canc_m) AS NCancelled;
bt03_sorted = ORDER bt03_res BY Month ASC;
STORE bt03_sorted INTO '/user/hadoopuser/bt03_cancelled_month' USING PigStorage(',');

-- BT04 + BT11: Carrier-level algebraic stats (total flights, cancelled flights)
c_proj = FOREACH dataset GENERATE UniqueCarrier AS Carrier, (Cancelled == '1' ? 1L : 0L) AS IsCanc;
g_car = GROUP c_proj BY Carrier;
car_stats = FOREACH g_car GENERATE group AS Carrier, COUNT_STAR(c_proj) AS TotalFlights, SUM(c_proj.IsCanc) AS CancelledFlights;

car_cnt_ord = ORDER (FOREACH car_stats GENERATE Carrier, TotalFlights) BY TotalFlights DESC;
bt04_top10 = LIMIT car_cnt_ord 10;
STORE bt04_top10 INTO '/user/hadoopuser/bt04_top10_carrier' USING PigStorage(',');

bt11_filt = FILTER car_stats BY TotalFlights >= 10000;
bt11_calc = FOREACH bt11_filt GENERATE Carrier, TotalFlights, CancelledFlights, ROUND_TO(100.0 * CancelledFlights / TotalFlights, 2) AS CancelPct;
bt11_ord = ORDER bt11_calc BY CancelPct DESC;
STORE bt11_ord INTO '/user/hadoopuser/bt11_cancel_rate_carrier' USING PigStorage(',');

-- BT05: 10 tuyen bay (Origin, Dest) nhieu chuyen nhat
r_proj = FOREACH dataset GENERATE Origin, Dest;
g_route = GROUP r_proj BY (Origin, Dest);
route_cnt = FOREACH g_route GENERATE group.Origin AS Origin, group.Dest AS Dest, COUNT_STAR(r_proj) AS NFlights;
route_ord = ORDER route_cnt BY NFlights DESC;
bt05_top10 = LIMIT route_ord 10;
STORE bt05_top10 INTO '/user/hadoopuser/bt05_top10_route' USING PigStorage(',');

-- BT06: Do tre ArrDelay trung binh theo DayOfWeek
dow_raw = FOREACH valid GENERATE (int)DayOfWeek AS DayOfWeek, ArrDelay;
g_dow = GROUP dow_raw BY DayOfWeek;
bt06_res = FOREACH g_dow GENERATE group AS DayOfWeek, ROUND_TO(AVG(dow_raw.ArrDelay), 2) AS AvgArrDelay, COUNT_STAR(dow_raw) AS NFlights;
bt06_sorted = ORDER bt06_res BY DayOfWeek ASC;
STORE bt06_sorted INTO '/user/hadoopuser/bt06_dow_delay' USING PigStorage(',');

-- BT07: Tong quang duong bay (Distance) theo hang - Top 5
dist_raw = FOREACH dataset GENERATE UniqueCarrier AS Carrier, (long)Distance AS Dist;
dist_ok = FILTER dist_raw BY Dist IS NOT NULL;
g_dist = GROUP dist_ok BY Carrier;
dist_tot = FOREACH g_dist GENERATE group AS Carrier, SUM(dist_ok.Dist) AS TotalDistance;
dist_ord = ORDER dist_tot BY TotalDistance DESC;
bt07_top5 = LIMIT dist_ord 5;
STORE bt07_top5 INTO '/user/hadoopuser/bt07_top5_distance' USING PigStorage(',');

-- BT09: 5 chuyen bay co ArrDelay lon nhat
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
arr_proj = FOREACH arr_ok GENERATE Year, Month, DayofMonth, UniqueCarrier, Origin, Dest, ArrDelay;
arr_ord = ORDER arr_proj BY ArrDelay DESC;
bt09_top5 = LIMIT arr_ord 5;
STORE bt09_top5 INTO '/user/hadoopuser/bt09_top5_delay_flights' USING PigStorage(',');

-- BT13: 5 hang co ArrDelay TB thap nhat JOIN voi carriers.csv
car_arr = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
g_car_arr = GROUP car_arr BY Carrier;
car_avg = FOREACH g_car_arr GENERATE group AS Carrier, ROUND_TO(AVG(car_arr.ArrDelay), 2) AS AvgArr, COUNT_STAR(car_arr) AS NFlights;
car_avg_ord = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_avg_ord 5;
STORE car_best5 INTO '/user/hadoopuser/bai3_best5_carrier' USING PigStorage(',');

carriers_raw = LOAD '/dataexpo/carriers.csv' USING PigStorage(',') AS (Code:chararray, Description:chararray);
carriers = FILTER carriers_raw BY Code != 'Code';
bt13_join = JOIN car_best5 BY Carrier LEFT OUTER, carriers BY Code;
bt13_res = FOREACH bt13_join GENERATE car_best5::Carrier AS Code, carriers::Description AS AirlineName, car_best5::AvgArr AS AvgArrDelay, car_best5::NFlights AS NFlights;
bt13_ord = ORDER bt13_res BY AvgArrDelay ASC;
STORE bt13_ord INTO '/user/hadoopuser/bt13_best5_named' USING PigStorage(',');

-- BT14: Phan loai muc do tre theo hang (algebraic 0/1 flags -> fast combiner)
lvl_raw = FOREACH arr_ok GENERATE UniqueCarrier AS Carrier,
    (ArrDelay <= 0 ? 1L : 0L) AS IsDungGio,
    ((ArrDelay > 0 AND ArrDelay <= 15) ? 1L : 0L) AS IsTreNhe,
    (ArrDelay > 15 ? 1L : 0L) AS IsTreNang;
g_lvl = GROUP lvl_raw BY Carrier;
bt14_agg = FOREACH g_lvl GENERATE group AS Carrier, COUNT_STAR(lvl_raw) AS Total,
           SUM(lvl_raw.IsDungGio) AS DungGio, SUM(lvl_raw.IsTreNhe) AS TreNhe, SUM(lvl_raw.IsTreNang) AS TreNang;
bt14_res = FOREACH bt14_agg GENERATE Carrier, Total, DungGio, TreNhe, TreNang,
           ROUND_TO(100.0 * DungGio / Total, 2) AS PctDungGio,
           ROUND_TO(100.0 * TreNhe / Total, 2) AS PctTreNhe,
           ROUND_TO(100.0 * TreNang / Total, 2) AS PctTreNang;
bt14_ord = ORDER bt14_res BY Total DESC;
STORE bt14_ord INTO '/user/hadoopuser/bt14_delay_level_carrier' USING PigStorage(',');
