-- BT15: Kich ban Bai 3 (5 hang co ArrDelay TB thap nhat) nhan tham so INPUT_PATH & OUTPUT_PATH & PARALLEL
SET default_parallel $PAR;
dataset_raw = LOAD '$INPUT_PATH'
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
car_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
car_grp = GROUP car_raw BY Carrier;
car_avg = FOREACH car_grp GENERATE group AS Carrier, ROUND_TO(AVG(car_raw.ArrDelay), 2) AS AvgArr, COUNT_STAR(car_raw) AS NFlights;
car_sorted = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_sorted 5;
STORE car_best5 INTO '$OUTPUT_PATH' USING PigStorage(',');
