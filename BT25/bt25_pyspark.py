#!/usr/bin/env python3
"""BT25: Viet lai Bai 3 (5 hang co ArrDelay TB thap nhat) bang PySpark DataFrame va do thoi gian."""
import time
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

t0 = time.time()
spark = SparkSession.builder.appName("Buoi04_BT25_PySpark_vs_Pig").master("local[*]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

paths = [f"hdfs://hadoop-master:9000/dataexpo/{y}.csv" for y in range(1987, 1997)]
df = spark.read.option("header", "true").option("nullValue", "NA").csv(paths)

valid = (
    df.select(
        F.col("UniqueCarrier").alias("Carrier"),
        F.col("ArrDelay").cast("int").alias("ArrDelay"),
        F.col("DepDelay").cast("int").alias("DepDelay"),
    )
    .filter(F.col("ArrDelay").isNotNull() & F.col("DepDelay").isNotNull())
)

best5 = (
    valid.groupBy("Carrier")
    .agg(
        F.round(F.avg("ArrDelay"), 2).alias("AvgArr"),
        F.count("*").alias("NFlights"),
    )
    .orderBy(F.col("AvgArr").asc())
    .limit(5)
)

best5.show(truncate=False)
elapsed = time.time() - t0
print(f"PySpark execution time: {elapsed:.2f} s")
spark.stop()
