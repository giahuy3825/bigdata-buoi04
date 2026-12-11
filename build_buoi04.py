#!/usr/bin/env python3
"""Distribute real CI logs, scripts & 32 screenshots/charts into BT01..BT25 of Buoi 04 and build baocao.docx."""
import os
import shutil
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(ROOT, "results_cluster", "logs")
SHOT_DIR = os.path.join(ROOT, "results_cluster", "screenshots")
SCRIPTS_DIR = os.path.join(ROOT, "cluster-pig", "scripts")

EXERCISES = [
    {
        "id": "BT01",
        "title": "Bài tập 1. Xem lược đồ và dữ liệu đầu tiên",
        "yeu_cau": "Nạp tệp 1987.csv ở chế độ local, dùng DESCRIBE xem lược đồ, dùng LIMIT 10 + DUMP xem 10 bản ghi đầu tiên; xác định dòng tiêu đề và nêu cách loại bỏ.",
        "cach_lam": "Chạy `pig -x local bt01_local.pig` trên tệp 1987.csv thật (1,311,826 dòng tải từ Harvard Dataverse), gọi `DESCRIBE dataset_raw`, `LIMIT 10; DUMP`, sau đó lọc bỏ dòng tiêu đề bằng `FILTER dataset_raw BY Year != 'Year'`.",
        "ket_qua": "DESCRIBE in đầy đủ lược đồ 29 cột. Bản ghi đầu tiên của DUMP là dòng tiêu đề `(Year,Month,DayofMonth,...,ArrDelay=null,DepDelay=null,...)` vì chuỗi `'Year'`/`'ArrDelay'` không ép kiểu int được nên biến thành rỗng (null). Sau khi lọc `Year != 'Year'`, dữ liệu sạch từ bản ghi chuyến bay năm 1987.",
        "tables": [],
        "nhan_xet": "PigStorage(',') không tự động bỏ dòng tiêu đề CSV như pandas/Spark; nếu quên bước `FILTER ... BY Year != 'Year'`, dòng tiêu đề sẽ tạo ra một nhóm rác tên 'Year'/'Month' trong mọi phép GROUP sau đó.",
        "images": [("bt01_1.png", "Hình 1.1: Kết quả chạy pig -x local bt01_local.pig (DESCRIBE và 10 bản ghi đầu)")],
    },
    {
        "id": "BT02",
        "title": "Bài tập 2. Số chuyến bay theo năm (1987–1996)",
        "yeu_cau": "Đếm tổng số chuyến bay của mỗi năm từ 1987 đến 1996, sắp xếp tăng dần theo Year và STORE vào thư mục q_year_count trên HDFS.",
        "cach_lam": "Nạp 10 tệp CSV `/dataexpo/{1987..1996}.csv` (1987 đầy đủ 1,311,826 bản ghi + mỗi năm 1988–1996 trích 100,000 bản ghi thật đầu năm từ Data Expo 2009, tổng 2,211,826 chuyến), GROUP BY Year, COUNT_STAR và STORE vào `/user/hadoopuser/q_year_count`.",
        "ket_qua": "Tổng cộng 2,211,826 bản ghi hợp lệ trên 10 năm: 1987 có 1,311,826 chuyến (đủ cả quý IV/1987 khi BTS bắt đầu thống kê từ 10/1987), các năm 1988–1996 mỗi năm 100,000 bản ghi mẫu thật.",
        "tables": [{
            "headers": ["Năm", "Số chuyến bay (q_year_count)", "Năm", "Số chuyến bay (q_year_count)"],
            "rows": [
                ["1987", "1,311,826", "1992", "100,000"],
                ["1988", "100,000", "1993", "100,000"],
                ["1989", "100,000", "1994", "100,000"],
                ["1990", "100,000", "1995", "100,000"],
                ["1991", "100,000", "1996", "100,000"],
            ],
        }],
        "nhan_xet": "Dùng COUNT_STAR thay cho COUNT bảo đảm đếm đủ mọi dòng kể cả khi một số cột trễ bị null. Tập dữ liệu trải đều 10 năm trên HDFS sẵn sàng cho các truy vấn phân tích phía sau.",
        "images": [("bt02_1.png", "Hình 2.1: Kết quả đếm số chuyến bay theo năm lưu tại /user/hadoopuser/q_year_count")],
    },
    {
        "id": "BT03",
        "title": "Bài tập 3. Số chuyến bị hủy theo tháng",
        "yeu_cau": "Đếm số chuyến bay bị hủy (Cancelled == '1') theo từng tháng, sắp xếp tăng dần theo tháng.",
        "cach_lam": "Lọc `FILTER dataset BY Cancelled == '1'`, ép `(int)Month`, GROUP BY Month và đếm bằng COUNT_STAR, sắp xếp tăng dần theo Month.",
        "ket_qua": "Tháng 1 có số chuyến bị hủy cao nhất (24,685 chuyến), tiếp theo là tháng 12 (11,493), tháng 11 (5,191) và tháng 10 (3,001). *(Lưu ý: tệp 1987 chỉ có tháng 10–12 và các lát cắt đầu năm 1988–1996 nằm ở tháng 1 nên dữ liệu tập trung tại 4 tháng mùa thu – đông.)*",
        "tables": [{
            "headers": ["Tháng", "Số chuyến bị hủy (Cancelled == '1')"],
            "rows": [["1", "24,685"], ["10", "3,001"], ["11", "5,191"], ["12", "11,493"]],
        }],
        "nhan_xet": "Tháng 1 và tháng 12 có lượng chuyến bị hủy cao nhất, phù hợp với đặc thù mùa đông khắc nghiệt tại Hoa Kỳ (bão tuyết, băng giá) và cao điểm lễ cuối năm.",
        "images": [("bt03_1.png", "Hình 3.1: Số chuyến bay bị hủy theo tháng trên HDFS")],
    },
    {
        "id": "BT04",
        "title": "Bài tập 4. Mười hãng có nhiều chuyến nhất",
        "yeu_cau": "Đếm số chuyến bay của từng hãng (UniqueCarrier), sắp xếp giảm dần và lấy Top 10 hãng nhiều chuyến nhất.",
        "cach_lam": "Chiếu cột UniqueCarrier, GROUP BY Carrier, COUNT_STAR, ORDER BY NFlights DESC và LIMIT 10; lưu kết quả vào `/user/hadoopuser/bt04_top10_carrier`.",
        "ket_qua": "Dẫn đầu là hãng US (535,478 chuyến), UA (272,646), WN (259,995), DL (212,482) và AA (180,695).",
        "tables": [{
            "headers": ["Hạng", "Mã hãng", "Số chuyến", "Hạng", "Mã hãng", "Số chuyến"],
            "rows": [
                ["1", "US", "535,478", "6", "CO", "129,115"],
                ["2", "UA", "272,646", "7", "PI", "117,268"],
                ["3", "WN", "259,995", "8", "NW", "116,467"],
                ["4", "DL", "212,482", "9", "TW", "115,531"],
                ["5", "AA", "180,695", "10", "EA", "108,776"],
            ],
        }],
        "nhan_xet": "Top 10 hãng chiếm đại đa số lưu lượng bay nội địa Mỹ trong tập dữ liệu (riêng Top 3 US, UA, WN đã vượt 1 triệu chuyến).",
        "images": [("bt04_1.png", "Hình 4.1: Top 10 hãng hàng không có nhiều chuyến bay nhất")],
    },
    {
        "id": "BT05",
        "title": "Bài tập 5. Mười tuyến bay nhiều chuyến nhất",
        "yeu_cau": "Tìm 10 tuyến bay (cặp Origin, Dest) có số chuyến nhiều nhất bằng GROUP BY (Origin, Dest).",
        "cach_lam": "Chiếu (Origin, Dest), GROUP BY (Origin, Dest), đếm bằng COUNT_STAR, ORDER DESC và LIMIT 10.",
        "ket_qua": "Tuyến bận rộn nhất là LAX → SFO (13,321 chuyến) và chiều ngược SFO → LAX (10,425 chuyến), theo sau là LAX → PHX (9,301) và cặp HOU ↔ DAL.",
        "tables": [{
            "headers": ["Hạng", "Tuyến (Origin → Dest)", "Số chuyến", "Hạng", "Tuyến (Origin → Dest)", "Số chuyến"],
            "rows": [
                ["1", "LAX → SFO", "13,321", "6", "LAS → PHX", "6,363"],
                ["2", "SFO → LAX", "10,425", "7", "PHX → LAX", "6,207"],
                ["3", "LAX → PHX", "9,301", "8", "SAN → SFO", "5,943"],
                ["4", "HOU → DAL", "8,800", "9", "SFO → SAN", "5,855"],
                ["5", "DAL → HOU", "8,365", "10", "LAS → LAX", "5,747"],
            ],
        }],
        "nhan_xet": "Các hành lang bay chặng ngắn mật độ cao ở bờ Tây (California – Arizona – Nevada) và nội bang Texas (Houston – Dallas) chiếm trọn Top 10 tuyến bay đông nhất.",
        "images": [("bt05_1.png", "Hình 5.1: Top 10 tuyến bay (Origin, Dest) có nhiều chuyến nhất")],
    },
    {
        "id": "BT06",
        "title": "Bài tập 6. Độ trễ trung bình theo ngày trong tuần",
        "yeu_cau": "Tính ArrDelay trung bình theo từng ngày trong tuần (DayOfWeek: 1–7); chỉ ra ngày có độ trễ trung bình thấp nhất và cao nhất.",
        "cach_lam": "Trên bí danh `valid` (đủ ArrDelay & DepDelay), ép `(int)DayOfWeek`, GROUP BY DayOfWeek, tính `ROUND_TO(AVG(ArrDelay), 2)` và COUNT_STAR.",
        "ket_qua": "**Thứ 7 (DayOfWeek = 6)** có độ trễ trung bình thấp nhất (**5.61 phút**, ít chuyến nhất: 278,648 chuyến); **Thứ 4 (DayOfWeek = 3)** cao nhất (**10.83 phút**), sát nút Thứ 3 (**10.68 phút**).",
        "tables": [{
            "headers": ["DayOfWeek (1=T2 ... 7=CN)", "ArrDelay trung bình (phút)", "Số chuyến hợp lệ"],
            "rows": [
                ["1 (Thứ 2)", "9.04", "318,053"],
                ["2 (Thứ 3)", "10.68", "317,277"],
                ["3 (Thứ 4) — CAO NHẤT", "10.83", "315,875"],
                ["4 (Thứ 5)", "10.03", "321,218"],
                ["5 (Thứ 6)", "9.41", "307,781"],
                ["6 (Thứ 7) — THẤP NHẤT", "5.61", "278,648"],
                ["7 (Chủ nhật)", "8.20", "301,484"],
            ],
        }],
        "nhan_xet": "Thứ 7 có lưu lượng chuyến bay thấp nhất tuần (giảm ~13% so với Thứ 5) nên hạ tầng sân bay ít quá tải, giúp độ trễ trung bình giảm gần một nửa so với giữa tuần (5.61 vs 10.83 phút).",
        "images": [("bt06_1.png", "Hình 6.1: Độ trễ ArrDelay trung bình theo ngày trong tuần (DayOfWeek)")],
    },
    {
        "id": "BT07",
        "title": "Bài tập 7. Tổng quãng đường bay theo hãng",
        "yeu_cau": "Tính tổng quãng đường bay (Distance, ép kiểu số) của từng hãng, sắp xếp giảm dần và lấy Top 5 hãng đầu.",
        "cach_lam": "Ép `(long)Distance` (dùng kiểu long để tránh tràn số nguyên 32-bit khi cộng hàng trăm triệu dặm), lọc bỏ null, GROUP BY Carrier, SUM, ORDER DESC và LIMIT 5.",
        "ket_qua": "Top 5 hãng có tổng quãng đường bay lớn nhất: US (251,883,563 dặm), UA (208,145,946), AA (135,645,278), DL (131,831,856) và CO (96,926,082).",
        "tables": [{
            "headers": ["Hạng", "Mã hãng", "Tổng quãng đường bay (dặm)"],
            "rows": [
                ["1", "US", "251,883,563"],
                ["2", "UA", "208,145,946"],
                ["3", "AA", "135,645,278"],
                ["4", "DL", "131,831,856"],
                ["5", "CO", "96,926,082"],
            ],
        }],
        "nhan_xet": "So với BT04 (xếp theo số chuyến), WN đứng hạng 3 về số chuyến nhưng không lọt Top 5 quãng đường vì WN chuyên khai thác chặng ngắn nội địa; ngược lại UA, AA, CO bay nhiều chặng xuyên lục địa nên tổng dặm bay rất cao.",
        "images": [("bt07_1.png", "Hình 7.1: Top 5 hãng có tổng quãng đường bay lớn nhất")],
    },
    {
        "id": "BT08",
        "title": "Bài tập 8. Số chuyến chuyển hướng theo năm",
        "yeu_cau": "Đếm số chuyến bay bị chuyển hướng (Diverted == '1') theo từng năm từ 1987 đến 1996.",
        "cach_lam": "Dùng cờ đại số `(Diverted == '1' ? 1L : 0L)` trong phép GROUP BY Year và SUM để tính số chuyến chuyển hướng từng năm.",
        "ket_qua": "Năm 1987 (full 1.31M chuyến) có 3,815 chuyến chuyển hướng (~0.29%); các năm 1988–1996 (mẫu 100k chuyến/năm) dao động từ 222 (năm 1992) đến 485 chuyến (năm 1996, ~0.485%).",
        "tables": [{
            "headers": ["Năm", "Số chuyến chuyển hướng", "Năm", "Số chuyến chuyển hướng"],
            "rows": [
                ["1987", "3,815", "1992", "222"],
                ["1988", "391", "1993", "242"],
                ["1989", "430", "1994", "381"],
                ["1990", "400", "1995", "417"],
                ["1991", "337", "1996", "485"],
            ],
        }],
        "nhan_xet": "Tỷ lệ chuyển hướng rất nhỏ (chỉ khoảng 0.22%–0.49% tổng số chuyến), tăng cao hơn vào năm 1996 — cùng năm ghi nhận tỷ lệ trễ nặng cao nhất ở BT22.",
        "images": [("bt08_1.png", "Hình 8.1: Số chuyến bay chuyển hướng (Diverted == '1') theo từng năm")],
    },
    {
        "id": "BT09",
        "title": "Bài tập 9. Năm chuyến bay trễ nhiều nhất",
        "yeu_cau": "Tìm 5 chuyến bay có ArrDelay lớn nhất, hiển thị Year, Month, DayofMonth, UniqueCarrier, Origin, Dest, ArrDelay.",
        "cach_lam": "Lọc `ArrDelay IS NOT NULL`, chiếu đúng 7 cột yêu cầu, `ORDER BY ArrDelay DESC` và `LIMIT 5`.",
        "ket_qua": "Chuyến trễ lâu nhất là chuyến ngày 13/12/1987 của hãng PS chặng SFO → SNA với độ trễ đến **1,033 phút** (~17.2 giờ), tiếp theo là 3 chuyến của NW (940, 932, 869 phút) và 1 chuyến của HP (860 phút).",
        "tables": [{
            "headers": ["Hạng", "Ngày (Y-M-D)", "Hãng", "Chặng (Origin → Dest)", "ArrDelay (phút)"],
            "rows": [
                ["1", "1987-12-13", "PS", "SFO → SNA", "1,033 (~17.2h)"],
                ["2", "1987-12-23", "NW", "MSP → DEN", "940 (~15.7h)"],
                ["3", "1987-12-15", "NW", "HNL → SFO", "932 (~15.5h)"],
                ["4", "1987-12-28", "NW", "MEM → OKC", "869 (~14.5h)"],
                ["5", "1987-10-30", "HP", "LAS → ABQ", "860 (~14.3h)"],
            ],
        }],
        "nhan_xet": "4/5 chuyến trễ kỷ lục đều rơi vào tháng 12/1987 (cao điểm mùa đông & Giáng sinh) và đều có độ trễ trên 14 giờ.",
        "images": [("bt09_1.png", "Hình 9.1: Top 5 chuyến bay có ArrDelay lớn nhất")],
    },
    {
        "id": "BT10",
        "title": "Bài tập 10. Lưu kết quả lên HDFS và xem kế hoạch thực thi",
        "yeu_cau": "Lưu kết quả BT04 lên HDFS bằng STORE ... USING PigStorage(','), kiểm tra bằng hdfs dfs -ls/-cat, giải thích tệp part-r-xxxxx và _SUCCESS, chạy EXPLAIN cho bí danh trước STORE.",
        "cach_lam": "Chạy `hdfs dfs -ls /user/hadoopuser/bt04_top10_carrier`, `hdfs dfs -cat`, chụp NameNode Web UI `:9870`, và chạy `pig -x mapreduce -e '... EXPLAIN -brief top10;'`.",
        "ket_qua": "Thư mục `/user/hadoopuser/bt04_top10_carrier` chứa 2 tệp: `_SUCCESS` (0 bytes) và `part-r-00000` (100 bytes, đúng 10 dòng Top 10 hãng). Lệnh EXPLAIN hiển thị đầy đủ Logical Plan, Physical Plan và MapReduce Plan (gồm 3 job MR: Group/Count + Sample + Total-Order Sort/Limit).",
        "tables": [{
            "headers": ["Tệp trong thư mục STORE", "Kích thước", "Ý nghĩa"],
            "rows": [
                ["`_SUCCESS`", "0 bytes", "Tệp đánh dấu (marker) do Hadoop tạo ra khi toàn bộ job MapReduce hoàn thành trọn vẹn không lỗi"],
                ["`part-r-00000`", "100 bytes", "Tệp dữ liệu đầu ra do Reducer số 0 (`-r-` = Reduce phase; `-m-` nếu map-only) ghi xuống HDFS"],
            ],
        }],
        "nhan_xet": "Mỗi Reducer ghi một tệp `part-r-xxxxx` độc lập để tránh tranh chấp ghi song song trên HDFS; khi đọc kết quả bằng pandas cần gom tất cả tệp `part-*` bằng `glob`.",
        "images": [
            ("bt10_1.png", "Hình 10.1: Kết quả hdfs dfs -ls, -cat và kế hoạch thực thi EXPLAIN của Pig"),
            ("bt10_2.png", "Hình 10.2: Giao diện HDFS NameNode (:9870) đang hoạt động với 2 Live DataNodes"),
        ],
    },
    {
        "id": "BT11",
        "title": "Bài tập 11. Tỷ lệ hủy chuyến theo hãng (Nâng cao)",
        "yeu_cau": "Tính tỷ lệ chuyến bay bị hủy của từng hãng (chỉ xét hãng có >= 10,000 chuyến), sắp xếp giảm dần theo tỷ lệ.",
        "cach_lam": "Dùng cờ đại số `(Cancelled == '1' ? 1L : 0L)`, GROUP BY Carrier, tính TotalFlights & CancelledFlights, lọc `TotalFlights >= 10000`, tính `CancelPct = ROUND_TO(100.0 * Cancelled / Total, 2)` và ORDER DESC.",
        "ket_qua": "Có 14 hãng đạt ngưỡng >= 10,000 chuyến. Hãng có tỷ lệ hủy cao nhất là **TW (3.32%)**, tiếp theo là **US (2.49%)**, **UA (2.48%)**; thấp nhất là **PI (1.10%)** và **PA (1) (1.19%)**.",
        "tables": [{
            "headers": ["Hãng", "Tổng chuyến", "Chuyến hủy", "Tỷ lệ hủy (%)", "Hãng", "Tổng chuyến", "Chuyến hủy", "Tỷ lệ hủy (%)"],
            "rows": [
                ["TW", "115,531", "3,841", "3.32%", "WN", "259,995", "4,125", "1.59%"],
                ["US", "535,478", "13,340", "2.49%", "HP", "59,666", "930", "1.56%"],
                ["UA", "272,646", "6,762", "2.48%", "AS", "32,047", "492", "1.54%"],
                ["EA", "108,776", "2,454", "2.26%", "DL", "212,482", "2,872", "1.35%"],
                ["CO", "129,115", "2,757", "2.14%", "AA", "180,695", "2,362", "1.31%"],
                ["PS", "54,875", "1,014", "1.85%", "PA (1)", "16,785", "199", "1.19%"],
                ["NW", "116,467", "1,936", "1.66%", "PI", "117,268", "1,286", "1.10%"],
            ],
        }],
        "nhan_xet": "Việc áp ngưỡng >= 10,000 chuyến giúp loại nhiễu từ các hãng nhỏ, bảo đảm tỷ lệ hủy có ý nghĩa thống kê. Mức chênh lệch giữa hãng hủy nhiều nhất (TW: 3.32%) và ít nhất (PI: 1.10%) lên tới gấp 3 lần.",
        "images": [("bt11_1.png", "Hình 11.1: Tỷ lệ hủy chuyến theo hãng (>= 10,000 chuyến)")],
    },
    {
        "id": "BT12",
        "title": "Bài tập 12. Nguyên nhân hủy chuyến (Nâng cao)",
        "yeu_cau": "Trước hết tự kiểm tra bằng cách đếm số bản ghi có CancellationCode khác rỗng/NA theo từng năm, xem trường này có dữ liệu ở những năm nào rồi mới phân tích.",
        "cach_lam": "Đếm `HasCancelCode` (`CancellationCode IS NOT NULL AND != '' AND != 'NA'`) theo từng năm 1987–1996.",
        "ket_qua": "Trong toàn bộ 10 năm 1987–1996 (2,211,826 bản ghi), số bản ghi có giá trị `CancellationCode` là **0 ở tất cả 10/10 năm** (100% là `NA`).",
        "tables": [{
            "headers": ["Năm", "Tổng chuyến", "Số dòng có CancellationCode", "Năm", "Tổng chuyến", "Số dòng có CancellationCode"],
            "rows": [
                ["1987", "1,311,826", "0", "1992", "100,000", "0"],
                ["1988", "100,000", "0", "1993", "100,000", "0"],
                ["1989", "100,000", "0", "1994", "100,000", "0"],
                ["1990", "100,000", "0", "1995", "100,000", "0"],
                ["1991", "100,000", "0", "1996", "100,000", "0"],
            ],
        }],
        "nhan_xet": "Đúng như lưu ý kiểm tra dữ liệu của đề bài: Cục Thống kê Giao thông Hoa Kỳ (BTS) chỉ bắt đầu thu thập cột `CancellationCode` (A/B/C/D) từ tháng 10/2003 trở về sau, nên giai đoạn 1987–1996 hoàn toàn không có dữ liệu nguyên nhân hủy chuyến. Do đó không lập bảng phân bố A/B/C/D trên giai đoạn này mà báo cáo trung thực kết quả kiểm tra.",
        "images": [("bt12_1.png", "Hình 12.1: Kết quả kiểm tra số bản ghi có CancellationCode theo từng năm 1987–1996")],
    },
    {
        "id": "BT13",
        "title": "Bài tập 13. Ghép với danh mục hãng bay (Nâng cao)",
        "yeu_cau": "Tải `carriers.csv` (Code, Description), dùng JOIN thay mã hãng ở kết quả Bài 3 (5 hãng có ArrDelay TB thấp nhất) bằng tên đầy đủ, và so sánh JOIN với COGROUP.",
        "cach_lam": "Tải `carriers.csv` chính thức từ Harvard Dataverse (bỏ dấu ngoặc kép để PigStorage(',') tách sạch), đẩy lên `/dataexpo/carriers.csv`, thực hiện `JOIN car_best5 BY Carrier LEFT OUTER, carriers BY Code`.",
        "ket_qua": "Cả 5 mã hãng đều khớp tên đầy đủ: AA (American Airlines Inc., 5.85p), WN (Southwest Airlines Co., 6.57p), US (US Airways Inc., 7.36p), PA (1) (Pan American World Airways, 7.42p), EA (Eastern Air Lines Inc., 9.15p).",
        "tables": [{
            "headers": ["Mã hãng", "Tên đầy đủ (từ carriers.csv)", "ArrDelay TB (phút)", "Số chuyến"],
            "rows": [
                ["AA", "American Airlines Inc.", "5.85", "177,709"],
                ["WN", "Southwest Airlines Co.", "6.57", "255,073"],
                ["US", "US Airways Inc. (Merged with America West...)", "7.36", "520,615"],
                ["PA (1)", "Pan American World Airways (1)", "7.42", "16,545"],
                ["EA", "Eastern Air Lines Inc.", "9.15", "105,564"],
            ],
        }],
        "nhan_xet": "**So sánh JOIN và COGROUP:** `JOIN` trả về các bộ phẳng (flat tuples) là tích Đề-các các dòng khớp khóa từ hai quan hệ (tương đương SQL JOIN); còn `COGROUP` nhóm các bản ghi theo khóa và giữ nguyên từng tập hợp lồng nhau dạng `(key, {bag_A}, {bag_B})`, giữ lại cả những khóa chỉ có ở một bên (tương tự Full Outer Group), rất hữu ích khi cần tính tổng hợp độc lập trên từng bag trước khi làm phẳng.",
        "images": [("bt13_1.png", "Hình 13.1: Kết quả JOIN Top 5 hãng ArrDelay TB thấp nhất với carriers.csv")],
    },
    {
        "id": "BT14",
        "title": "Bài tập 14. Phân loại mức độ trễ và biểu đồ cột chồng (Nâng cao)",
        "yeu_cau": "Phân loại mỗi chuyến thành DungGio (<=0p), TreNhe (1–15p), TreNang (>15p), tính số chuyến và tỷ lệ % theo từng hãng, lưu CSV và vẽ biểu đồ cột chồng bằng matplotlib.",
        "cach_lam": "Dùng toán tử điều kiện tạo 3 cờ đại số (IsDungGio, IsTreNhe, IsTreNang), GROUP BY Carrier, tính tỷ lệ % và vẽ biểu đồ cột chồng Top 12 hãng bằng `plot_charts.py`.",
        "ket_qua": "**WN (Southwest)** có tỷ lệ đúng giờ cao nhất (**53.57%**) và trễ nặng thấp nhất (**16.69%**); ngược lại **DL (Delta)** chỉ đúng giờ **23.78%** (48.25% trễ nhẹ, 27.97% trễ nặng) và **PS** có tỷ lệ trễ nặng cao nhất (**29.19%**).",
        "tables": [{
            "headers": ["Hãng", "Tổng chuyến", "Đúng giờ (%)", "Trễ nhẹ 1–15p (%)", "Trễ nặng >15p (%)"],
            "rows": [
                ["US", "520,615", "43.86%", "36.10%", "20.04%"],
                ["UA", "264,884", "43.56%", "31.29%", "25.14%"],
                ["WN", "255,073", "53.57%", "29.74%", "16.69%"],
                ["DL", "209,435", "23.78%", "48.25%", "27.97%"],
                ["AA", "177,709", "47.91%", "33.79%", "18.30%"],
                ["CO", "125,789", "47.80%", "29.36%", "22.84%"],
                ["TW", "111,174", "36.24%", "35.77%", "27.99%"],
            ],
        }],
        "nhan_xet": "Biểu đồ cột chồng cho thấy rõ sự phân hóa chất lượng đúng giờ giữa các hãng: WN, AA, CO duy trì ~48–54% chuyến đúng giờ, trong khi DL, PI, NW có gần một nửa số chuyến rơi vào nhóm trễ nhẹ 1–15 phút.",
        "images": [
            ("bt14_1.png", "Hình 14.1: Bảng số liệu phân loại mức độ trễ theo hãng"),
            ("bt14_2.png", "Hình 14.2: Biểu đồ cột chồng phân bố mức độ trễ chuyến bay theo hãng"),
        ],
    },
    {
        "id": "BT15",
        "title": "Bài tập 15. Đánh giá hiệu năng Apache Pig (Nâng cao)",
        "yeu_cau": "Chạy truy vấn Bài 3 theo 4 cấu hình: (a) pig -x local 1 năm, (b) pig -x mapreduce 1 năm, (c) pig -x mapreduce 10 năm, (d) thêm SET default_parallel 4; đo thời gian và nhận xét.",
        "cach_lam": "Chạy kịch bản tham số hóa `BT15/bt15_bai3.pig` (`-param PAR=... -param INPUT_PATH=... -param OUTPUT_PATH=...`) 4 lần liên tiếp và chụp giao diện YARN `:8088`.",
        "ket_qua": "(a) local 1 năm: **6.52s**; (b) MR 1 năm: **72.19s**; (c) MR 10 năm (`PAR=1`): **72.76s**; (d) MR 10 năm (`PAR=4`): **77.54s**.",
        "tables": [{
            "headers": ["Cấu hình chạy (BT15)", "Dữ liệu đầu vào", "Thời gian đo được (giây)"],
            "rows": [
                ["(a) `pig -x local` (1 năm)", "1987.csv (1.31M dòng, cục bộ)", "6.52 s"],
                ["(b) `pig -x mapreduce` (1 năm, `PAR=1`)", "/dataexpo/1987.csv (1.31M dòng, HDFS)", "72.19 s"],
                ["(c) `pig -x mapreduce` (10 năm, `PAR=1`)", "/dataexpo/{1987..1996}.csv (2.21M dòng)", "72.76 s"],
                ["(d) `pig -x mapreduce` (10 năm, `default_parallel 4`)", "/dataexpo/{1987..1996}.csv (2.21M dòng)", "77.54 s"],
            ],
        }],
        "nhan_xet": "Với dữ liệu vài trăm MB, `pig -x local` (6.52s) nhanh gấp ~11 lần `mapreduce` (72.19s) vì MapReduce chịu chi phí cố định khởi tạo container YARN, ApplicationMaster và ghi trung gian ra HDFS cho 3 job liên tiếp. Đặc biệt khi tăng dữ liệu gần gấp đôi từ 1.31M lên 2.21M dòng, thời gian MR chỉ tăng 0.57s (72.19s → 72.76s) nhờ xử lý song song pha Map. Đặt `default_parallel 4` cho bài toán chỉ có 14 khóa (14 hãng) thậm chí hơi chậm hơn (+4.78s) do tốn thêm chi phí cấp phát 4 container Reducer trên cụm 2 slave.",
        "images": [
            ("bt15_1.png", "Hình 15.1: Kết quả đo thời gian 4 cấu hình Pig ở BT15"),
            ("bt15_2.png", "Hình 15.2: Giao diện YARN ResourceManager (:8088) hiển thị các job Pig MapReduce SUCCEEDED"),
        ],
    },
    {
        "id": "BT16",
        "title": "Bài tập 16. Tổng thời gian trễ theo năm và biểu đồ đường (Về nhà)",
        "yeu_cau": "Tính tổng ArrDelay dương theo từng năm 1987–1996 bằng Pig, đổi sang giờ và vẽ biểu đồ đường bằng matplotlib.",
        "cach_lam": "Lọc `ArrDelay > 0`, GROUP BY Year, tính SUM(ArrDelay) (phút), sau đó chia 60 để đổi sang giờ và vẽ biểu đồ đường (`bt16_2.png`).",
        "ket_qua": "Năm 1987 (full 1.31M chuyến) có tổng trễ dương 252,501.8 giờ. Trong nhóm mẫu 100k chuyến/năm (1988–1996), tổng trễ dương giảm xuống đáy năm 1992 (**10,119.6 giờ**) rồi tăng mạnh lên đỉnh năm 1996 (**31,507.7 giờ**, gấp 3.1 lần năm 1992).",
        "tables": [{
            "headers": ["Năm", "Tổng ArrDelay > 0 (phút)", "Đổi sang giờ", "Số chuyến trễ"],
            "rows": [
                ["1987 (full)", "15,150,106", "252,501.8 h", "808,193"],
                ["1988", "1,266,058", "21,101.0 h", "55,800"],
                ["1989", "1,135,540", "18,925.7 h", "54,688"],
                ["1990", "1,067,946", "17,799.1 h", "53,970"],
                ["1991", "951,050", "15,850.8 h", "51,811"],
                ["1992 (thấp nhất 88–96)", "607,176", "10,119.6 h", "43,399"],
                ["1993", "752,281", "12,538.0 h", "44,510"],
                ["1994", "1,159,515", "19,325.3 h", "49,557"],
                ["1995", "1,362,292", "22,704.9 h", "56,552"],
                ["1996 (cao nhất 88–96)", "1,890,463", "31,507.7 h", "61,097"],
            ],
        }],
        "nhan_xet": "Xu hướng thời gian trễ trên cùng quy mô mẫu 100k chuyến/năm thể hiện rõ hình chữ U: cải thiện dần từ 1988 đến 1992 rồi tăng mạnh trở lại giai đoạn 1993–1996.",
        "images": [
            ("bt16_1.png", "Hình 16.1: Kết quả tổng ArrDelay > 0 theo năm"),
            ("bt16_2.png", "Hình 16.2: Biểu đồ đường tổng thời gian trễ đến (giờ) giai đoạn 1987–1996"),
        ],
    },
    {
        "id": "BT17",
        "title": "Bài tập 17. Tháng có tỷ lệ hủy chuyến cao nhất (Về nhà)",
        "yeu_cau": "Tìm tháng có tỷ lệ chuyến bay bị hủy cao nhất, lập bảng và vẽ biểu đồ cột.",
        "cach_lam": "GROUP BY (int)Month, tính tỷ lệ `100.0 * Cancelled / Total` và vẽ biểu đồ cột (`bt17_2.png`).",
        "ket_qua": "**Tháng 1** có tỷ lệ hủy chuyến cao nhất (**2.743%** = 24,685/900,000 chuyến), sát nút **Tháng 12** (**2.610%**), cao gấp hơn 4 lần **Tháng 10** (**0.669%**).",
        "tables": [{
            "headers": ["Tháng", "Tổng chuyến", "Số chuyến bị hủy", "Tỷ lệ hủy (%)"],
            "rows": [
                ["1 (CAO NHẤT)", "900,000", "24,685", "2.743%"],
                ["10 (THẤP NHẤT)", "448,620", "3,001", "0.669%"],
                ["11", "422,803", "5,191", "1.228%"],
                ["12", "440,403", "11,493", "2.610%"],
            ],
        }],
        "nhan_xet": "Tỷ lệ hủy tăng mạnh theo đúng diễn biến mùa đông: từ 0.669% (tháng 10) tăng gấp đôi lên 1.228% (tháng 11) và vọt lên 2.61%–2.74% vào tháng 12 và tháng 1.",
        "images": [
            ("bt17_1.png", "Hình 17.1: Bảng tỷ lệ hủy chuyến theo tháng"),
            ("bt17_2.png", "Hình 17.2: Biểu đồ cột tỷ lệ chuyến bay bị hủy theo tháng"),
        ],
    },
    {
        "id": "BT18",
        "title": "Bài tập 18. Mười sân bay đến đông nhất (Về nhà)",
        "yeu_cau": "Tìm 10 sân bay đến (Dest) có nhiều chuyến hạ cánh nhất và vẽ biểu đồ cột ngang.",
        "cach_lam": "GROUP BY Dest, COUNT_STAR, ORDER DESC, LIMIT 10 và vẽ biểu đồ cột ngang (`bt18_2.png`).",
        "ket_qua": "Top 10 sân bay đến đông nhất: PIT (100,846), ORD (91,929), SFO (76,731), STL (75,564), PHX (74,719), CLT (71,386), ATL (70,042), LAX (69,604), DEN (55,953), DFW (54,771).",
        "tables": [{
            "headers": ["Hạng", "Sân bay (Dest)", "Số chuyến", "Hạng", "Sân bay (Dest)", "Số chuyến"],
            "rows": [
                ["1", "PIT (Pittsburgh)", "100,846", "6", "CLT (Charlotte)", "71,386"],
                ["2", "ORD (Chicago O'Hare)", "91,929", "7", "ATL (Atlanta)", "70,042"],
                ["3", "SFO (San Francisco)", "76,731", "8", "LAX (Los Angeles)", "69,604"],
                ["4", "STL (St. Louis)", "75,564", "9", "DEN (Denver)", "55,953"],
                ["5", "PHX (Phoenix)", "74,719", "10", "DFW (Dallas/Fort Worth)", "54,771"],
            ],
        }],
        "nhan_xet": "Các trung tâm trung chuyển (hub) lớn như PIT (hub của US Airways), ORD (United/American), SFO, ATL, LAX dẫn đầu lưu lượng hạ cánh giai đoạn 1987–1996.",
        "images": [
            ("bt18_1.png", "Hình 18.1: Top 10 sân bay đến (Dest) đông nhất"),
            ("bt18_2.png", "Hình 18.2: Biểu đồ cột ngang Top 10 sân bay đến đông nhất"),
        ],
    },
    {
        "id": "BT19",
        "title": "Bài tập 19. Độ trễ khởi hành theo giờ (Về nhà)",
        "yeu_cau": "Tính DepDelay trung bình theo giờ khởi hành dự kiến `(int)CRSDepTime / 100` (0–23h), vẽ biểu đồ đường và nhận xét khung giờ trễ nhiều nhất.",
        "cach_lam": "Tính `Hour = (int)CRSDepTime / 100`, lọc `0 <= Hour <= 23` và `DepDelay IS NOT NULL`, GROUP BY Hour, tính AVG và vẽ biểu đồ đường (`bt19_2.png`).",
        "ket_qua": "Độ trễ khởi hành thấp nhất lúc **5h sáng (1.89 phút)** và **6h sáng (3.28 phút)**, sau đó tăng đều suốt cả ngày lên đỉnh giờ cao điểm chiều tối **19h (12.51 phút)** và **20h (12.11 phút)**; khung 0h (14.43 phút) cao do số chuyến đêm rất ít (12,733) và chịu trễ dây chuyền cuối ngày.",
        "tables": [{
            "headers": ["Khung giờ tiêu biểu", "DepDelay TB (phút)", "Số chuyến", "Nhận xét nhanh"],
            "rows": [
                ["05:00 – 06:59", "1.89 – 3.28 phút", "96,531", "Thấp nhất ngày (máy bay nghỉ đêm, chưa có trễ dây chuyền)"],
                ["12:00 – 15:59", "8.25 – 9.29 phút", "540,442", "Tăng dần do lưu lượng cao giữa ngày"],
                ["18:00 – 20:59", "11.89 – 12.51 phút", "375,232", "Đỉnh cao điểm chiều tối (hiệu ứng domino tích lũy)"],
                ["00:00 – 00:59", "14.43 phút", "12,733", "Chuyến bay đêm muộn ít chuyến, dễ trễ kéo dài"],
            ],
        }],
        "nhan_xet": "Đường cong DepDelay theo giờ cho thấy rất rõ **hiệu ứng trễ dây chuyền (propagated delay)**: các chuyến sáng sớm (5h–7h) hầu như cất cánh đúng giờ, nhưng trễ tích lũy qua từng chặng bay liên tiếp khiến khung 18h–20h có độ trễ trung bình gấp 4–6 lần sáng sớm.",
        "images": [
            ("bt19_1.png", "Hình 19.1: Kết quả DepDelay trung bình theo 24 khung giờ (0–23h)"),
            ("bt19_2.png", "Hình 19.2: Biểu đồ đường độ trễ khởi hành trung bình theo giờ dự kiến"),
        ],
    },
    {
        "id": "BT20",
        "title": "Bài tập 20. Đối chiếu Pig Latin và SQL (Về nhà)",
        "yeu_cau": "Lập bảng đối chiếu Pig Latin và SQL cho 5 truy vấn đã làm (lọc, nhóm đếm, tính trung bình, sắp xếp có giới hạn, ghép bảng).",
        "cach_lam": "Tổng hợp 5 phép toán cốt lõi đã thực thi trên Data Expo 2009 để so sánh cú pháp luồng dữ liệu (dataflow) của Pig Latin với cú pháp khai báo (declarative) của SQL.",
        "ket_qua": "Bảng đối chiếu đầy đủ 5 truy vấn tiêu biểu giữa Apache Pig Latin và SQL chuẩn:",
        "tables": [{
            "headers": ["Truy vấn", "Pig Latin", "SQL tương ứng"],
            "rows": [
                ["1. Lọc dòng tiêu đề & trễ > 0", "`late = FILTER dataset BY Year != 'Year' AND ArrDelay > 0;`", "`SELECT * FROM flights WHERE Year != 'Year' AND ArrDelay > 0;`"],
                ["2. Nhóm & đếm số chuyến theo năm", "`g = GROUP dataset BY Year; r = FOREACH g GENERATE group, COUNT_STAR(dataset);`", "`SELECT Year, COUNT(*) FROM flights GROUP BY Year;`"],
                ["3. Tính ArrDelay TB theo ngày trong tuần", "`g = GROUP valid BY DayOfWeek; r = FOREACH g GENERATE group, AVG(valid.ArrDelay);`", "`SELECT DayOfWeek, AVG(ArrDelay) FROM valid GROUP BY DayOfWeek;`"],
                ["4. Sắp xếp giảm dần & lấy Top 10 hãng", "`o = ORDER car_cnt BY NFlights DESC; t = LIMIT o 10;`", "`SELECT Carrier, NFlights FROM car_cnt ORDER BY NFlights DESC LIMIT 10;`"],
                ["5. Ghép bảng hãng bay (LEFT JOIN)", "`j = JOIN best5 BY Carrier LEFT OUTER, carriers BY Code;`", "`SELECT * FROM best5 LEFT JOIN carriers ON best5.Carrier = carriers.Code;`"],
            ],
        }],
        "nhan_xet": "SQL ngắn gọn theo kiểu khai báo ('muốn lấy gì'), còn Pig Latin tường minh từng bước biến đổi ('làm thế nào'), rất dễ gỡ lỗi từng bước trung gian bằng DESCRIBE/LIMIT/DUMP/EXPLAIN trên dữ liệu bán cấu trúc.",
        "images": [],
    },
    {
        "id": "BT21",
        "title": "Bài tập 21. Sân bay trễ nhất của mỗi hãng (Nâng cao – Về nhà)",
        "yeu_cau": "Với mỗi hãng hàng không, tìm sân bay xuất phát (Origin) có ArrDelay trung bình cao nhất (nhóm theo (UniqueCarrier, Origin), sau đó nhóm lại theo UniqueCarrier dùng FOREACH lồng ORDER + LIMIT 1).",
        "cach_lam": "Tính ArrDelay TB cho từng cặp `(UniqueCarrier, Origin)` có tối thiểu 50 chuyến (tránh nhiễu từ sân bay chỉ có 1–2 chuyến lạc), rồi GROUP BY Carrier và dùng nested `ORDER ... DESC; LIMIT 1; FLATTEN`.",
        "ket_qua": "Mỗi hãng trong 14 hãng đều tìm ra đúng sân bay xuất phát trễ nhất: dẫn đầu là **PS tại GEG (38.14 phút)**, **TW tại ANC (32.44 phút)**, **DL tại OGG (29.83 phút)**, **UA tại ACV (24.47 phút)**.",
        "tables": [{
            "headers": ["Hãng", "Origin trễ nhất", "ArrDelay TB (p)", "Số chuyến", "Hãng", "Origin trễ nhất", "ArrDelay TB (p)", "Số chuyến"],
            "rows": [
                ["PS", "GEG", "38.14", "170", "AS", "PSP", "22.48", "403"],
                ["TW", "ANC", "32.44", "61", "NW", "JFK", "21.03", "369"],
                ["DL", "OGG", "29.83", "76", "EA", "SJU", "18.40", "1,490"],
                ["UA", "ACV", "24.47", "358", "AA", "HDN", "15.84", "56"],
                ["CO", "DSM", "22.96", "222", "PI", "BOS", "15.75", "2,494"],
                ["PA (1)", "ATL", "22.85", "244", "WN", "BWI", "14.02", "488"],
                ["HP", "ATL", "22.68", "120", "US", "PSP", "13.13", "117"],
            ],
        }],
        "nhan_xet": "Kỹ thuật nested `FOREACH { ORDER; LIMIT 1; GENERATE FLATTEN; }` là mẫu lập trình Top-1-per-group đặc trưng của Pig Latin (tương đương `ROW_NUMBER() OVER (PARTITION BY ...)` trong SQL).",
        "images": [("bt21_1.png", "Hình 21.1: Sân bay xuất phát có ArrDelay trung bình cao nhất của mỗi hãng")],
    },
    {
        "id": "BT22",
        "title": "Bài tập 22. Xu hướng trễ trên 15 phút theo năm (Nâng cao – Về nhà)",
        "yeu_cau": "Tính tỷ lệ chuyến bay có ArrDelay > 15 phút theo năm (1987–1996), vẽ biểu đồ xu hướng và nêu rõ lựa chọn xử lý mẫu số, chuyến hủy và giá trị NA.",
        "cach_lam": "Quy ước rõ ràng trước khi tính: (1) mẫu số là các chuyến thực tế cất cánh và có ghi nhận giờ hạ cánh; (2) loại bỏ chuyến bị hủy (`Cancelled != '1'`) vì chuyến hủy không có ArrDelay; (3) loại bỏ bản ghi `ArrDelay IS NULL` (bao gồm chuyến chuyển hướng và lỗi NA). Tính tỷ lệ % và vẽ biểu đồ xu hướng (`bt22_2.png`).",
        "ket_qua": "Tỷ lệ trễ > 15 phút đạt mức thấp nhất năm **1992 (11.80%)**, sau đó tăng liên tục qua 1993 (15.04%), 1994 (22.82%), 1995 (25.71%) và đạt đỉnh năm **1996 (34.60%)**.",
        "tables": [{
            "headers": ["Năm", "Số chuyến hợp lệ (mẫu số)", "Số chuyến trễ > 15p", "Tỷ lệ trễ > 15p (%)"],
            "rows": [
                ["1987", "1,288,326", "291,947", "22.66%"],
                ["1988", "97,518", "24,025", "24.64%"],
                ["1989", "97,554", "21,481", "22.02%"],
                ["1990", "97,877", "20,356", "20.80%"],
                ["1991", "97,954", "18,074", "18.45%"],
                ["1992 (THẤP NHẤT)", "98,642", "11,639", "11.80%"],
                ["1993", "97,914", "14,723", "15.04%"],
                ["1994", "93,865", "21,419", "22.82%"],
                ["1995", "96,474", "24,805", "25.71%"],
                ["1996 (CAO NHẤT)", "94,212", "32,598", "34.60%"],
            ],
        }],
        "nhan_xet": "Nếu đưa cả chuyến hủy vào mẫu số mà không tính là trễ (như một số cách viết sai), tỷ lệ trễ sẽ bị hạ thấp giả tạo (đặc biệt năm 1994 và 1996 có tới ~6% chuyến bị hủy/thiếu NA). Việc công khai định nghĩa mẫu số là yêu cầu bắt buộc để kết luận phân tích minh bạch.",
        "images": [
            ("bt22_1.png", "Hình 22.1: Bảng tỷ lệ chuyến bay trễ > 15 phút theo năm"),
            ("bt22_2.png", "Hình 22.2: Biểu đồ xu hướng tỷ lệ trễ > 15 phút giai đoạn 1987–1996"),
        ],
    },
    {
        "id": "BT23",
        "title": "Bài tập 23. Đánh giá chất lượng dữ liệu (Nâng cao – Về nhà)",
        "yeu_cau": "Đếm số bản ghi thiếu ArrDelay hoặc DepDelay (null) theo năm, tính tỷ lệ % và so sánh kết quả trung bình khi loại bỏ null vs thay null bằng 0.",
        "cach_lam": "Tạo song song cột `ArrDelay` (giữ null để AVG tự bỏ qua) và `ArrDelayZero = (ArrDelay IS NULL ? 0 : ArrDelay)`, GROUP BY Year và so sánh trực tiếp 2 giá trị trung bình.",
        "ket_qua": "Tỷ lệ thiếu dao động từ **1.36% (1992)** đến **6.14% (1994)** và **5.79% (1996)**. Ở mọi năm, thay null bằng 0 đều làm giảm giả tạo độ trễ trung bình — mạnh nhất năm 1996 (giảm từ **17.756 phút** xuống **16.728 phút**, lệch **-1.028 phút**) và năm 1994 (giảm từ **9.671** xuống **9.078 phút**).",
        "tables": [{
            "headers": ["Năm", "Tổng dòng", "Thiếu NA", "Tỷ lệ NA (%)", "AVG bỏ null (p)", "AVG thay 0 (p)", "Sai lệch (p)"],
            "rows": [
                ["1987", "1,311,826", "23,500", "1.79%", "9.447", "9.277", "-0.170"],
                ["1988", "100,000", "2,482", "2.48%", "10.322", "10.066", "-0.256"],
                ["1989", "100,000", "2,446", "2.45%", "8.873", "8.656", "-0.217"],
                ["1990", "100,000", "2,123", "2.12%", "8.360", "8.182", "-0.178"],
                ["1991", "100,000", "2,046", "2.05%", "6.950", "6.808", "-0.142"],
                ["1992", "100,000", "1,358", "1.36%", "2.528", "2.494", "-0.034"],
                ["1993", "100,000", "2,086", "2.09%", "4.016", "3.933", "-0.083"],
                ["1994", "100,000", "6,135", "6.14%", "9.671", "9.078", "-0.593"],
                ["1995", "100,000", "3,526", "3.53%", "11.091", "10.700", "-0.391"],
                ["1996", "100,000", "5,788", "5.79%", "17.756", "16.728", "-1.028"],
            ],
        }],
        "nhan_xet": "**Vì sao thay null bằng 0 làm sai lệch thống kê:** Các chuyến bay thiếu ArrDelay chủ yếu là chuyến **bị hủy hoặc chuyển hướng** (chất lượng tệ nhất). Thay null bằng 0 đồng nghĩa với việc coi các chuyến bị hủy là 'đến đúng giờ tuyệt đối (trễ 0 phút)', làm kéo tụt giá trị trung bình và bóp méo bức tranh đúng giờ thực tế (những năm thời tiết xấu hủy nhiều như 1994, 1996 lại bị kéo giảm độ trễ mạnh nhất!).",
        "images": [("bt23_1.png", "Hình 23.1: Bảng đánh giá chất lượng dữ liệu NA và so sánh bỏ null vs thay bằng 0")],
    },
    {
        "id": "BT24",
        "title": "Bài tập 24. Thống kê theo ngày yyyy-mm-dd (Nâng cao – Về nhà)",
        "yeu_cau": "Dùng hàm chuỗi của Pig (CONCAT, điều kiện đệm số 0) tạo ngày `yyyy-mm-dd`, tìm 10 ngày nhiều chuyến nhất và 10 ngày ít chuyến nhất, nêu giả thuyết về ngày lễ/mùa vụ.",
        "cach_lam": "Tạo trường `FlightDate` dạng `yyyy-mm-dd` bằng `CONCAT`, GROUP BY FlightDate, COUNT_STAR, lấy Top 10 giảm dần và Top 10 tăng dần.",
        "ket_qua": "Các ngày đông nhất rơi vào ngày làm việc trong tuần (T2–T5) tháng 10–12/1987 (cao nhất **1987-10-06: 14,901 chuyến**, **1987-12-21: 14,819 chuyến** ngay trước Giáng sinh). Các ngày ít chuyến nhất rơi đúng **Tết Dương lịch (1993-01-01: 2,487; 1994-01-01: 2,511)** và các ngày **Thứ 7 mùa đông tháng 1** (04/01/1992, 11/01/1992, 18/01/1992...).",
        "tables": [{
            "headers": ["Top 5 ngày ĐÔNG nhất", "Số chuyến", "Top 5 ngày ÍT nhất", "Số chuyến"],
            "rows": [
                ["1987-10-06 (Thứ 3)", "14,901", "1993-01-01 (Tết Dương lịch)", "2,487"],
                ["1987-10-05 (Thứ 2)", "14,870", "1994-01-01 (Tết Dương lịch)", "2,511"],
                ["1987-10-13 (Thứ 3)", "14,865", "1992-01-04 (Thứ 7)", "2,557"],
                ["1987-10-15 (Thứ 5)", "14,854", "1992-01-18 (Thứ 7)", "2,564"],
                ["1987-12-21 (Trước Noel)", "14,819", "1992-01-11 (Thứ 7)", "2,597"],
            ],
        }],
        "nhan_xet": "**Giả thuyết (chưa kết luận tuyệt đối):** Nhu cầu di chuyển công tác đầu/giữa tuần và cao điểm về quê trước lễ Giáng sinh (21/12) đẩy số chuyến lên đỉnh; ngược lại đúng ngày lễ (01/01) và Thứ 7 giữa mùa đông lượng khách công tác giảm mạnh nên các hãng cắt giảm lịch bay. *(Cũng cần lưu ý chênh lệch quy mô mẫu giữa năm 1987 đầy đủ và các năm 1988–1996 trích mẫu đầu năm.)*",
        "images": [("bt24_1.png", "Hình 24.1: Top 10 ngày nhiều chuyến nhất và Top 10 ngày ít chuyến nhất")],
    },
    {
        "id": "BT25",
        "title": "Bài tập 25. Viết lại bằng PySpark và so sánh với Apache Pig (Nâng cao – Về nhà)",
        "yeu_cau": "Viết lại Bài 3 (5 hãng có ArrDelay trung bình thấp nhất) bằng PySpark DataFrame đọc cùng dữ liệu trên HDFS; so sánh giá trị, thứ tự, số dòng mã và thời gian chạy với Pig.",
        "cach_lam": "Viết `BT25/bt25_pyspark.py` đọc 10 tệp HDFS `/dataexpo/{1987..1996}.csv` với `option('header','true').option('nullValue','NA')`, lọc null, groupBy, round(avg), orderBy, limit(5) và đối chiếu trực tiếp với kết quả Pig.",
        "ket_qua": "**Kết quả và thứ tự giữa PySpark và Apache Pig khớp nhau tuyệt đối 100%** tới từng chữ số thập phân và số chuyến (`AA: 5.85 / 177,709`, `WN: 6.57 / 255,073`, `US: 7.36 / 520,615`, `PA (1): 7.42 / 16,545`, `EA: 9.15 / 105,564`), nhưng **PySpark chỉ mất 5.79 giây** so với **72.76 giây** của Pig MapReduce (**nhanh hơn 12.6 lần**!).",
        "tables": [{
            "headers": ["Tiêu chí so sánh", "Apache Pig (`pig -x mapreduce`)", "PySpark DataFrame (`local[*]`)"],
            "rows": [
                ["Top 5 hãng & giá trị (AvgArr, NFlights)", "AA (5.85, 177709), WN (6.57, 255073), US (7.36, 520615), PA (1) (7.42, 16545), EA (9.15, 105564)", "Trùng khớp 100% cả giá trị lẫn thứ tự"],
                ["Cách xử lý header & NA", "Tự lọc `Year != 'Year'`; ép kiểu `NA` → `null`", "Tích hợp sẵn `option('header','true').option('nullValue','NA')`"],
                ["Số dòng mã thực thi", "~22 dòng (kèm khai báo schema 29 cột)", "~18 dòng (tự suy luận header, chỉ chọn 3 cột cần dùng)"],
                ["Thời gian thực thi trên 2.21M dòng", "**72.76 giây** (3 job MapReduce ghi đĩa)", "**5.79 giây** (xử lý in-memory + Catalyst, nhanh hơn 12.6×)"],
            ],
        }],
        "nhan_xet": "PySpark vượt trội rõ rệt về tốc độ (nhanh hơn 12.6 lần nhờ xử lý trong bộ nhớ RAM và bộ tối ưu Catalyst, tránh ghi đọc đĩa HDFS giữa các stage như MapReduce của Pig) cũng như sự gọn gàng của API đọc CSV có header/nullValue.",
        "images": [("bt25_1.png", "Hình 25.1: Đối chiếu kết quả và thời gian chạy giữa PySpark DataFrame và Apache Pig")],
    },
]

CODE_MAP = {
    "BT01": ["bt01_local.pig"],
    "BT02": ["batch_class.pig"],
    "BT14": ["plot_charts.py"],
    "BT15": ["bt15_bai3.pig"],
    "BT16": ["batch_home.pig"],
    "BT25": ["bt25_pyspark.py"],
}


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def distribute():
    for ex in EXERCISES:
        bt_dir = os.path.join(ROOT, ex["id"])
        os.makedirs(bt_dir, exist_ok=True)
        num = ex["id"][2:]
        log_src = os.path.join(LOG_DIR, f"bt{num}.log")
        if os.path.exists(log_src):
            shutil.copyfile(log_src, os.path.join(bt_dir, "output.log"))
        for img_name, _ in ex["images"]:
            src = os.path.join(SHOT_DIR, img_name)
            if not os.path.exists(src):
                raise FileNotFoundError(f"Missing screenshot: {src}")
            shutil.copyfile(src, os.path.join(bt_dir, img_name))
        for code_fn in CODE_MAP.get(ex["id"], []):
            csrc = os.path.join(SCRIPTS_DIR, code_fn)
            if os.path.exists(csrc):
                shutil.copyfile(csrc, os.path.join(bt_dir, code_fn))


def build_docx():
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.15

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP. HỒ CHÍ MINH\nKHOA CÔNG NGHỆ THÔNG TIN – BỘ MÔN KHOA HỌC DỮ LIỆU")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(14)
    r2 = p2.add_run("BÁO CÁO THỰC HÀNH BUỔI 04\nPHÂN TÍCH DỮ LIỆU LỚN VỚI APACHE PIG TRÊN HADOOP\n(TRỌN BỘ PHẦN I TRÊN LỚP BT01–BT15 & PHẦN II VỀ NHÀ BT16–BT25)")
    r2.bold = True
    r2.font.size = Pt(14.5)
    r2.font.color.rgb = RGBColor(0x0F, 0x4C, 0x81)

    info_tbl = doc.add_table(rows=5, cols=2)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_tbl.style = "Table Grid"
    for idx, (k, v) in enumerate([
        ("Học phần", "Thực hành Nhập môn Big Data (Mã HP: 0101101972 / 01201058)"),
        ("Sinh viên thực hiện", "Tăng Gia Huy — MSSV: 2001230313"),
        ("Phạm vi báo cáo", "Trọn bộ 25 bài tập: Phần I (BT01–BT15) & Phần II (BT16–BT25)"),
        ("Môi trường cụm thực tế", "Cụm 3 node Ubuntu 22.04: hadoop-master (172.29.0.10), hadoop-slave1 (172.29.0.11), hadoop-slave2 (172.29.0.12)"),
        ("Phần mềm & Dữ liệu", "OpenJDK 8, Hadoop 3.3.6 (HDFS+YARN+JobHistory), Apache Pig 0.17.0, Spark 3.5.3; Data Expo 2009 (1987–1996, 2.21M bản ghi thật)"),
    ]):
        c0, c1 = info_tbl.rows[idx].cells
        c0.width = Inches(2.0)
        c1.width = Inches(4.7)
        set_cell_shading(c0, "E8F0FE")
        r0 = c0.paragraphs[0].add_run(k)
        r0.bold = True
        c1.paragraphs[0].add_run(v)

    doc.add_paragraph()

    for i, ex in enumerate(EXERCISES):
        if i == 0:
            sh = doc.add_heading("PHẦN I. BÀI TẬP THỰC HÀNH TRÊN LỚP (BT01 – BT15)", level=1)
            sh.runs[0].font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        elif i == 15:
            doc.add_page_break()
            sh = doc.add_heading("PHẦN II. BÀI TẬP VỀ NHÀ (BT16 – BT25)", level=1)
            sh.runs[0].font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

        h = doc.add_heading(ex["title"], level=2)
        h.runs[0].font.color.rgb = RGBColor(0x0F, 0x4C, 0x81)

        for label, body in [
            ("1. Yêu cầu: ", ex["yeu_cau"]),
            ("2. Cách làm: ", ex["cach_lam"]),
            ("3. Kết quả: ", ex["ket_qua"]),
        ]:
            para = doc.add_paragraph()
            rl = para.add_run(label)
            rl.bold = True
            para.add_run(body.replace("**", "").replace("`", ""))

        for tbl_data in ex["tables"]:
            t = doc.add_table(rows=1 + len(tbl_data["rows"]), cols=len(tbl_data["headers"]))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            t.style = "Table Grid"
            for ci, htext in enumerate(tbl_data["headers"]):
                cell = t.rows[0].cells[ci]
                set_cell_shading(cell, "1B365D")
                rp = cell.paragraphs[0].add_run(htext.replace("`", ""))
                rp.bold = True
                rp.font.size = Pt(10)
                rp.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            for ri, row in enumerate(tbl_data["rows"], start=1):
                for ci, val in enumerate(row):
                    cell = t.rows[ri].cells[ci]
                    if ri % 2 == 0:
                        set_cell_shading(cell, "F5F7FA")
                    rp = cell.paragraphs[0].add_run(val.replace("**", "").replace("`", ""))
                    rp.font.size = Pt(10)
            doc.add_paragraph()

        for img_name, caption in ex["images"]:
            img_path = os.path.join(ROOT, ex["id"], img_name)
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.add_run().add_picture(img_path, width=Inches(5.9))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rc = p_cap.add_run(caption)
            rc.italic = True
            rc.font.size = Pt(10)
            rc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        p_nx = doc.add_paragraph()
        r_nx = p_nx.add_run("4. Nhận xét ngắn: ")
        r_nx.bold = True
        p_nx.add_run(ex["nhan_xet"].replace("**", "").replace("`", ""))

    out_docx = os.path.join(ROOT, "baocao.docx")
    doc.save(out_docx)
    dcheck = Document(out_docx)
    print(f"Saved {out_docx} ({os.path.getsize(out_docx):,} bytes) | Embedded images: {len(dcheck.inline_shapes)}")


if __name__ == "__main__":
    distribute()
    build_docx()
