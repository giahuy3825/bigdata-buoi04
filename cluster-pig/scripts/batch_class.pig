-- Multi-query Pig script for Buoi 04 Phan I (BT02-BT09, BT11-BT14 + Bai 3) on 10 years (1987-1996)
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

-- BT02: So chuyen bay theo nam (1987-1996)
g_year = GROUP dataset BY Year;
q_year_cnt = FOREACH g_year GENERATE group AS Year, COUNT_STAR(dataset) AS NFlights;
q_year_sorted = ORDER q_year_cnt BY Year ASC;
STORE q_year_sorted INTO '/user/hadoopuser/q_year_count' USING PigStorage(',');

-- BT03: So chuyen bi huy theo thang
canc = FILTER dataset BY Cancelled == '1';
canc_m = FOREACH canc GENERATE (int)Month AS Month;
g_canc_m = GROUP canc_m BY Month;
bt03_res = FOREACH g_canc_m GENERATE group AS Month, COUNT_STAR(canc_m) AS NCancelled;
bt03_sorted = ORDER bt03_res BY Month ASC;
STORE bt03_sorted INTO '/user/hadoopuser/bt03_cancelled_month' USING PigStorage(',');

-- BT04: 10 hang co nhieu chuyen nhat
g_car_all = GROUP dataset BY UniqueCarrier;
car_cnt = FOREACH g_car_all GENERATE group AS Carrier, COUNT_STAR(dataset) AS NFlights;
car_cnt_ord = ORDER car_cnt BY NFlights DESC;
bt04_top10 = LIMIT car_cnt_ord 10;
STORE bt04_top10 INTO '/user/hadoopuser/bt04_top10_carrier' USING PigStorage(',');

-- BT05: 10 tuyen bay (Origin, Dest) nhieu chuyen nhat
g_route = GROUP dataset BY (Origin, Dest);
route_cnt = FOREACH g_route GENERATE group.Origin AS Origin, group.Dest AS Dest, COUNT_STAR(dataset) AS NFlights;
route_ord = ORDER route_cnt BY NFlights DESC;
bt05_top10 = LIMIT route_ord 10;
STORE bt05_top10 INTO '/user/hadoopuser/bt05_top10_route' USING PigStorage(',');

-- BT06: Do tre ArrDelay trung binh theo ngay trong tuan (DayOfWeek)
dow_raw = FOREACH valid GENERATE (int)DayOfWeek AS DayOfWeek, ArrDelay;
g_dow = GROUP dow_raw BY DayOfWeek;
bt06_res = FOREACH g_dow GENERATE group AS DayOfWeek, ROUND_TO(AVG(dow_raw.ArrDelay), 2) AS AvgArrDelay, COUNT_STAR(dow_raw) AS NFlights;
bt06_sorted = ORDER bt06_res BY DayOfWeek ASC;
STORE bt06_sorted INTO '/user/hadoopuser/bt06_dow_delay' USING PigStorage(',');

-- BT07: Tong quang duong bay (Distance) theo hang - Top 5
dist_raw = FOREACH dataset GENERATE UniqueCarrier AS Carrier, (int)Distance AS Dist;
dist_ok = FILTER dist_raw BY Dist IS NOT NULL;
g_dist = GROUP dist_ok BY Carrier;
dist_tot = FOREACH g_dist GENERATE group AS Carrier, SUM(dist_ok.Dist) AS TotalDistance;
dist_ord = ORDER dist_tot BY TotalDistance DESC;
bt07_top5 = LIMIT dist_ord 5;
STORE bt07_top5 INTO '/user/hadoopuser/bt07_top5_distance' USING PigStorage(',');

-- BT08: So chuyen chuyen huong (Diverted == '1') theo nam
div = FILTER dataset BY Diverted == '1';
g_div = GROUP div BY Year;
bt08_res = FOREACH g_div GENERATE group AS Year, COUNT_STAR(div) AS NDiverted;
bt08_sorted = ORDER bt08_res BY Year ASC;
STORE bt08_sorted INTO '/user/hadoopuser/bt08_diverted_year' USING PigStorage(',');

-- BT09: 5 chuyen bay co ArrDelay lon nhat
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
arr_proj = FOREACH arr_ok GENERATE Year, Month, DayofMonth, UniqueCarrier, Origin, Dest, ArrDelay;
arr_ord = ORDER arr_proj BY ArrDelay DESC;
bt09_top5 = LIMIT arr_ord 5;
STORE bt09_top5 INTO '/user/hadoopuser/bt09_top5_delay_flights' USING PigStorage(',');

-- BT11: Ty le huy chuyen theo hang (>= 10,000 chuyen)
bt11_calc = FOREACH g_car_all {
    c_only = FILTER dataset BY Cancelled == '1';
    GENERATE group AS Carrier, COUNT_STAR(dataset) AS TotalFlights, COUNT_STAR(c_only) AS CancelledFlights,
             ROUND_TO(100.0 * COUNT_STAR(c_only) / COUNT_STAR(dataset), 2) AS CancelPct;
};
bt11_filt = FILTER bt11_calc BY TotalFlights >= 10000;
bt11_ord = ORDER bt11_filt BY CancelPct DESC;
STORE bt11_ord INTO '/user/hadoopuser/bt11_cancel_rate_carrier' USING PigStorage(',');

-- BT12: Kiem tra so ban ghi co CancellationCode khac rong/NA theo nam
bt12_calc = FOREACH g_year {
    has_code = FILTER dataset BY (CancellationCode IS NOT NULL) AND (CancellationCode != '') AND (CancellationCode != 'NA');
    GENERATE group AS Year, COUNT_STAR(dataset) AS TotalFlights, COUNT_STAR(has_code) AS HasCancelCode;
};
bt12_ord = ORDER bt12_calc BY Year ASC;
STORE bt12_ord INTO '/user/hadoopuser/bt12_cancel_code_by_year' USING PigStorage(',');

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

-- BT14: Phan loai muc do tre theo hang (DungGio, TreNhe, TreNang)
lvl_raw = FOREACH arr_ok GENERATE UniqueCarrier AS Carrier,
    (ArrDelay <= 0 ? 'DungGio' : (ArrDelay <= 15 ? 'TreNhe' : 'TreNang')) AS Level;
g_lvl_car = GROUP lvl_raw BY Carrier;
bt14_res = FOREACH g_lvl_car {
    dg = FILTER lvl_raw BY Level == 'DungGio';
    tn = FILTER lvl_raw BY Level == 'TreNhe';
    tna = FILTER lvl_raw BY Level == 'TreNang';
    GENERATE group AS Carrier,
             COUNT_STAR(lvl_raw) AS Total,
             COUNT_STAR(dg) AS DungGio,
             COUNT_STAR(tn) AS TreNhe,
             COUNT_STAR(tna) AS TreNang,
             ROUND_TO(100.0 * COUNT_STAR(dg) / COUNT_STAR(lvl_raw), 2) AS PctDungGio,
             ROUND_TO(100.0 * COUNT_STAR(tn) / COUNT_STAR(lvl_raw), 2) AS PctTreNhe,
             ROUND_TO(100.0 * COUNT_STAR(tna) / COUNT_STAR(lvl_raw), 2) AS PctTreNang;
};
bt14_ord = ORDER bt14_res BY Total DESC;
STORE bt14_ord INTO '/user/hadoopuser/bt14_delay_level_carrier' USING PigStorage(',');
