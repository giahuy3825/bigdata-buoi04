-- BT01: Nap 1987.csv o che do local, xem luoc do (DESCRIBE) va 10 ban ghi dau (LIMIT 10 + DUMP)
dataset_raw = LOAD '/home/hadoopuser/dataexpo_local/1987.csv'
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

DESCRIBE dataset_raw;
first10 = LIMIT dataset_raw 10;
DUMP first10;

dataset = FILTER dataset_raw BY Year != 'Year';
first5_clean = LIMIT dataset 5;
DUMP first5_clean;
