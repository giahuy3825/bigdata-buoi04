#!/usr/bin/env bash
set -u

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RES_DIR="$ROOT_DIR/results_cluster"
LOG_DIR="$RES_DIR/logs"
SHOT_DIR="$RES_DIR/screenshots"
OUT_DIR="$RES_DIR/pig_outputs"

mkdir -p "$LOG_DIR" "$SHOT_DIR" "$OUT_DIR"
chmod -R 777 "$RES_DIR"

CHROME_BIN="$(command -v google-chrome || command -v chromium-browser || command -v chromium || true)"

capture_web() {
  local url="$1"
  local out_png="$2"
  if [ -n "$CHROME_BIN" ]; then
    "$CHROME_BIN" --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage \
      --window-size=1440,900 --virtual-time-budget=6000 \
      --screenshot="$out_png" "$url" >/dev/null 2>&1 || true
    echo "Captured $out_png from $url"
  fi
}

run_master() {
  docker exec -u hadoopuser hadoop-master bash -lc "source /etc/profile.d/hadoop_pig.sh; $1"
}

echo "=== [INIT] Starting Hadoop HDFS + YARN + JobHistoryServer ==="
run_master "hdfs namenode -format -force" >/dev/null 2>&1
run_master "start-dfs.sh"
sleep 8
run_master "hdfs dfsadmin -safemode wait"
run_master "start-yarn.sh"
sleep 6
run_master "mapred --daemon start historyserver"
sleep 4
run_master "jps && pig -version"

echo "=== [DATA] Downloading real Data Expo 2009 dataset (1987-1996 + carriers.csv) ==="
run_master "mkdir -p /home/hadoopuser/dataexpo_local && cd /home/hadoopuser/dataexpo_local
# Download carriers.csv and strip double quotes for clean PigStorage(',') matching
curl -fSL --retry 3 'https://dataverse.harvard.edu/api/access/datafile/1374931' -o carriers_raw.csv
python3 -c '
import csv
with open(\"carriers_raw.csv\", encoding=\"utf-8\", errors=\"replace\") as f, open(\"carriers.csv\", \"w\", newline=\"\", encoding=\"utf-8\") as g:
    r = csv.reader(f)
    w = csv.writer(g)
    for row in r:
        if len(row) >= 2:
            w.writerow([row[0].strip(), row[1].replace(\",\", \" \").strip()])
'
# Download full 1987.csv (1.3M rows)
curl -fSL --retry 3 'https://dataverse.harvard.edu/api/access/datafile/1375005' -o 1987.csv.bz2
bunzip2 -f 1987.csv.bz2

# Download 1988-1996 and extract 250,000 real records per year (total ~3.56M real records across 10 years)
declare -A IDS=(
  [1988]=1375004 [1989]=1375003 [1990]=1375002 [1991]=1375001
  [1992]=1375000 [1993]=1374999 [1994]=1374998 [1995]=1374997 [1996]=1374996
)
for yr in 1988 1989 1990 1991 1992 1993 1994 1995 1996; do
  echo \"Downloading \$yr.csv.bz2...\"
  curl -fSL --retry 3 \"https://dataverse.harvard.edu/api/access/datafile/\${IDS[\$yr]}\" -o \"\${yr}.csv.bz2\"
  (bzcat \"\${yr}.csv.bz2\" | head -n 100001 > \"\${yr}.csv\") || true
  rm -f \"\${yr}.csv.bz2\"
done
ls -lh /home/hadoopuser/dataexpo_local/*.csv
"

echo "=== [HDFS] Uploading 10-year dataset to /dataexpo ==="
run_master "hdfs dfs -mkdir -p /dataexpo && hdfs dfs -put -f /home/hadoopuser/dataexpo_local/{1987..1996}.csv /dataexpo/ && hdfs dfs -put -f /home/hadoopuser/dataexpo_local/carriers.csv /dataexpo/"
run_master "hdfs dfs -ls -h /dataexpo" | tee "$LOG_DIR/hdfs_dataexpo.log"

echo "=== [BT01] Local Pig DESCRIBE & LIMIT 10 on 1987.csv ==="
{
  echo "\$ pig -x local /scripts/bt01_local.pig"
  run_master "pig -x local /scripts/bt01_local.pig 2>/tmp/bt01.err | head -n 35"
} | tee "$LOG_DIR/bt01.log"

echo "=== [BATCH 1] Running Pig MapReduce multi-query for BT02-BT09 & BT11-BT14 ==="
run_master "pig -x mapreduce /scripts/batch_class.pig >/results/logs/batch_class_debug.log 2>&1" || {
  tail -n 60 "$LOG_DIR/batch_class_debug.log"
  exit 1
}
echo "batch_class.pig completed successfully!"

echo "=== [BATCH 2] Running Pig MapReduce multi-query for BT16-BT19 & BT21-BT24 ==="
run_master "pig -x mapreduce /scripts/batch_home.pig >/results/logs/batch_home_debug.log 2>&1" || {
  tail -n 60 "$LOG_DIR/batch_home_debug.log"
  exit 1
}
echo "batch_home.pig completed successfully!"

# Dump HDFS outputs into individual btXX.log files AND copy to /results/pig_outputs/
dump_hdfs_bt() {
  local bt="$1"
  local hdfs_dir="$2"
  local title="$3"
  {
    echo "### $title"
    echo "\$ hdfs dfs -cat $hdfs_dir/part-*"
    run_master "hdfs dfs -cat $hdfs_dir/part-*"
  } | tee "$LOG_DIR/${bt}.log"
  run_master "rm -rf /results/pig_outputs/$(basename $hdfs_dir) && hdfs dfs -get $hdfs_dir /results/pig_outputs/$(basename $hdfs_dir)"
}

dump_hdfs_bt "bt02" "/user/hadoopuser/q_year_count" "BT02: So chuyen bay theo nam (1987-1996)"
dump_hdfs_bt "bt03" "/user/hadoopuser/bt03_cancelled_month" "BT03: So chuyen bi huy theo thang"
dump_hdfs_bt "bt04" "/user/hadoopuser/bt04_top10_carrier" "BT04: 10 hang co nhieu chuyen nhat"
dump_hdfs_bt "bt05" "/user/hadoopuser/bt05_top10_route" "BT05: 10 tuyen bay (Origin, Dest) nhieu chuyen nhat"
dump_hdfs_bt "bt06" "/user/hadoopuser/bt06_dow_delay" "BT06: ArrDelay trung binh theo DayOfWeek"
dump_hdfs_bt "bt07" "/user/hadoopuser/bt07_top5_distance" "BT07: Top 5 hang co tong quang duong bay lon nhat"
dump_hdfs_bt "bt08" "/user/hadoopuser/bt08_diverted_year" "BT08: So chuyen chuyen huong theo nam"
dump_hdfs_bt "bt09" "/user/hadoopuser/bt09_top5_delay_flights" "BT09: 5 chuyen bay co ArrDelay lon nhat"
dump_hdfs_bt "bt11" "/user/hadoopuser/bt11_cancel_rate_carrier" "BT11: Ty le huy chuyen theo hang (>= 10,000 chuyen)"
dump_hdfs_bt "bt12" "/user/hadoopuser/bt12_cancel_code_by_year" "BT12: Kiem tra so ban ghi co CancellationCode theo nam (1987-1996)"
dump_hdfs_bt "bt13" "/user/hadoopuser/bt13_best5_named" "BT13: Top 5 hang ArrDelay TB thap nhat JOIN voi carriers.csv"
dump_hdfs_bt "bt14" "/user/hadoopuser/bt14_delay_level_carrier" "BT14: Phan loai muc do tre theo hang (DungGio, TreNhe, TreNang)"
dump_hdfs_bt "bt16" "/user/hadoopuser/bt16_arr_delay_year" "BT16: Tong ArrDelay duong theo nam (phut)"
dump_hdfs_bt "bt17" "/user/hadoopuser/bt17_cancel_rate_month" "BT17: Ty le huy chuyen theo thang (1-12)"
dump_hdfs_bt "bt18" "/user/hadoopuser/bt18_top10_dest" "BT18: Top 10 san bay den (Dest) dong nhat"
dump_hdfs_bt "bt19" "/user/hadoopuser/bt19_dep_delay_hour" "BT19: DepDelay trung binh theo gio du kien (0-23)"
dump_hdfs_bt "bt21" "/user/hadoopuser/bt21_worst_origin_per_carrier" "BT21: San bay xuat phat co ArrDelay TB cao nhat cua moi hang"
dump_hdfs_bt "bt22" "/user/hadoopuser/bt22_late15_trend_year" "BT22: Ty le chuyen bay tre > 15 phut theo nam"
dump_hdfs_bt "bt23" "/user/hadoopuser/bt23_data_quality" "BT23: Ty le thieu ArrDelay/DepDelay va so sanh bo null vs thay 0"

{
  echo "### BT24: Top 10 ngay nhieu chuyen nhat (yyyy-mm-dd)"
  echo "\$ hdfs dfs -cat /user/hadoopuser/bt24_top10_days/part-*"
  run_master "hdfs dfs -cat /user/hadoopuser/bt24_top10_days/part-*"
  echo ""
  echo "### BT24: Top 10 ngay it chuyen nhat (yyyy-mm-dd)"
  echo "\$ hdfs dfs -cat /user/hadoopuser/bt24_bot10_days/part-*"
  run_master "hdfs dfs -cat /user/hadoopuser/bt24_bot10_days/part-*"
} | tee "$LOG_DIR/bt24.log"

echo "=== [BT10] HDFS STORE directory listing & EXPLAIN plan ==="
{
  echo "\$ hdfs dfs -ls /user/hadoopuser/bt04_top10_carrier"
  run_master "hdfs dfs -ls /user/hadoopuser/bt04_top10_carrier"
  echo "\$ hdfs dfs -cat /user/hadoopuser/bt04_top10_carrier/part-*"
  run_master "hdfs dfs -cat /user/hadoopuser/bt04_top10_carrier/part-*"
  echo ""
  echo "\$ pig -x mapreduce -e 'EXPLAIN bt04_top10'"
  run_master "pig -x mapreduce -e \"
dataset_raw = LOAD '/dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv' USING PigStorage(',') AS (Year:chararray,Month:chararray,DayofMonth:chararray,DayOfWeek:chararray,DepTime:chararray,CRSDepTime:chararray,ArrTime:chararray,CRSArrTime:chararray,UniqueCarrier:chararray);
dataset = FILTER dataset_raw BY Year != 'Year';
g = GROUP dataset BY UniqueCarrier;
c = FOREACH g GENERATE group AS Carrier, COUNT_STAR(dataset) AS NFlights;
o = ORDER c BY NFlights DESC;
top10 = LIMIT o 10;
EXPLAIN -brief top10;
\" 2>/dev/null | grep -E 'MapReduce Plan|MapReduce node|Map Plan|Reduce Plan|Global Sort|Limit|Store|Load|Local Rearrange|Package' | head -n 35"
} | tee "$LOG_DIR/bt10.log"

echo "=== [BT15] Pig performance benchmark (local 1yr, MR 1yr, MR 10yr, MR 10yr parallel=4) ==="
{
  t0=$(date +%s.%N)
  run_master "rm -rf /tmp/bt15_local_out && pig -x local -param PAR=1 -param INPUT_PATH=/home/hadoopuser/dataexpo_local/1987.csv -param OUTPUT_PATH=/tmp/bt15_local_out /scripts/bt15_bai3.pig >/tmp/bt15_a.out 2>&1"
  t1=$(date +%s.%N)
  echo "(a) pig -x local (1 nam - 1987.csv, 1.31M dong): $(python3 -c "print(f'{float(\"$t1\") - float(\"$t0\"):.2f} s')")"

  t0=$(date +%s.%N)
  run_master "hdfs dfs -rm -r -f /user/hadoopuser/bt15_mr1 >/dev/null 2>&1; pig -x mapreduce -param PAR=1 -param INPUT_PATH=/dataexpo/1987.csv -param OUTPUT_PATH=/user/hadoopuser/bt15_mr1 /scripts/bt15_bai3.pig >/tmp/bt15_b.out 2>&1"
  t1=$(date +%s.%N)
  echo "(b) pig -x mapreduce (1 nam - 1987.csv, default_parallel=1): $(python3 -c "print(f'{float(\"$t1\") - float(\"$t0\"):.2f} s')")"

  t0=$(date +%s.%N)
  run_master "hdfs dfs -rm -r -f /user/hadoopuser/bt15_mr10_p1 >/dev/null 2>&1; pig -x mapreduce -param PAR=1 -param INPUT_PATH='/dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv' -param OUTPUT_PATH=/user/hadoopuser/bt15_mr10_p1 /scripts/bt15_bai3.pig >/tmp/bt15_c.out 2>&1"
  t1=$(date +%s.%N)
  echo "(c) pig -x mapreduce (10 nam - 3.56M dong, default_parallel=1): $(python3 -c "print(f'{float(\"$t1\") - float(\"$t0\"):.2f} s')")"

  t0=$(date +%s.%N)
  run_master "hdfs dfs -rm -r -f /user/hadoopuser/bt15_mr10_p4 >/dev/null 2>&1; pig -x mapreduce -param PAR=4 -param INPUT_PATH='/dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv' -param OUTPUT_PATH=/user/hadoopuser/bt15_mr10_p4 /scripts/bt15_bai3.pig >/tmp/bt15_d.out 2>&1"
  t1=$(date +%s.%N)
  echo "(d) pig -x mapreduce (10 nam - 3.56M dong, SET default_parallel 4): $(python3 -c "print(f'{float(\"$t1\") - float(\"$t0\"):.2f} s')")"
  echo ""
  echo "Ket qua Top 5 hang tu Pig (10 nam):"
  run_master "hdfs dfs -cat /user/hadoopuser/bt15_mr10_p4/part-*"
} | tee "$LOG_DIR/bt15.log"

echo "=== [BT25] PySpark DataFrame rewrite of Bai 3 & comparison with Pig ==="
{
  echo "\$ spark-submit --master 'local[*]' /scripts/bt25_pyspark.py"
  run_master "/home/hadoopuser/spark-3.5.3/bin/spark-submit --master 'local[*]' /scripts/bt25_pyspark.py 2>/tmp/bt25.err"
  echo ""
  echo "### Doi chieu ket qua tu Apache Pig (bai3_best5_carrier):"
  run_master "hdfs dfs -cat /user/hadoopuser/bai3_best5_carrier/part-*"
} | tee "$LOG_DIR/bt25.log"

echo "=== [CHARTS & WEB UI] Plotting matplotlib charts & capturing Web UIs ==="
run_master "python3 /scripts/plot_charts.py"
capture_web "http://localhost:8088/cluster" "$SHOT_DIR/bt15_2.png"
capture_web "http://localhost:9870/dfshealth.html#tab-overview" "$SHOT_DIR/bt10_2.png"

echo "=== ALL BUOI 04 (BT01-BT25) COMPLETED ==="
