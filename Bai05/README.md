# Bài 05 · Cam kết hai pha và phục hồi WAL

**Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh**  
Khoa Công nghệ Thông tin 2 · INT1405 Hệ thống Phân tán

| Sinh viên | Mã sinh viên | Email trường | GitHub |
|---|---|---|---|
| Trần Bá Nhật | N23DCCN043 | n23dccn043@student.ptithcm.edu.vn | [Chyeonma](https://github.com/Chyeonma) |

## Thông tin mô tả bài tập

**Chương 05 · Quản lý giao dịch, điều khiển đồng thời, phục hồi và chịu lỗi**  
*Two-Phase Commit (2PC) Simulator*

Mô phỏng giao thức cam kết hai pha (2PC). Các bên phải đi đến cùng một quyết định cho mỗi giao dịch và có khả năng phục hồi trạng thái sau khi một tiến trình dừng.

**Công nghệ và kiến trúc theo đề** · Python, Java hoặc Go. Một máy chủ điều phối (Coordinator) và 3 máy chủ thành viên (Participant) giao tiếp qua socket. Mỗi bên có nhật ký ghi trước (WAL) trên đĩa.

### Yêu cầu thực hiện

1. Ở pha bỏ phiếu, ghi nhận bắt đầu giao dịch và gửi `VOTE_REQUEST` tới ba thành viên. Mỗi thành viên ghi phiếu và phản hồi `VOTE_COMMIT` hoặc `VOTE_ABORT`.

2. Ở pha quyết định, chỉ chọn `GLOBAL_COMMIT` khi tất cả thành viên đồng ý. Nếu có phiếu từ chối, chọn `GLOBAL_ABORT`. Gửi quyết định, cho các thành viên hoàn tất hoặc hoàn tác và trả `ACK`.

3. Ghi nối tiếp và đồng bộ mọi chuyển trạng thái vào WAL cục bộ **trước khi** gửi thông điệp tương ứng. Nhật ký phải phân biệt được các giao dịch.

4. Mô phỏng một thành viên bỏ phiếu hủy. Thử dừng và khởi động lại một thành viên, đọc WAL và phục hồi theo quyết định hợp lệ. Đối chiếu trạng thái cuối ở các bên.

5. Giải thích trường hợp thành viên đã bỏ phiếu đồng ý nhưng chưa biết quyết định cuối, vì sao 2PC có thể bị chặn và cách tiếp tục sau khi phục hồi.

### Sản phẩm cần nộp

Mã nguồn bộ điều phối và các thành viên, tệp WAL của từng bên, nhật ký thử lỗi và khởi động lại, báo cáo thiết kế về phục hồi và giới hạn của 2PC.

Theo quy định nộp bài, kho mã nguồn cần có mô tả đề, hướng dẫn cài đặt và chạy, dữ liệu mẫu nếu có và ảnh chụp chương trình đã chạy.

### Tiêu chí chấm điểm

Điểm tối đa của bài là 10 điểm.

- 40% máy trạng thái 2PC, 30% WAL đồng bộ.
- 20% mô phỏng sự cố và phục hồi, 10% tài liệu thiết kế.

**Nguồn đề** · Bài giảng 05, trang PDF 53–54. Bảng `distributed_systems_lab_assignments.xlsx`, tab `Group 2 - Midterm Exam Labs`, dòng 6.

<details>
<summary>Nguyên văn yêu cầu và tiêu chí chấm trong bảng giao bài</summary>

**Lecture**

Lecture 05

**Lab Assignment Title**

Two-Phase Commit (2PC) Simulator

**Language / Stack**

Python, Java, or Go (Sockets + WAL)

**Architecture & Core Technical Task**

1 Coordinator + 3 Participant socket servers with synchronous Write-Ahead Logging (WAL) and abort/reboot recovery.

**Key Deliverables**

Coordinator & participant code, WAL log files, failure injection trace, design report.

**Full Grading Rubric Summary**

• 2PC Protocol & State Machines (40%): Correct VOTE_REQUEST, GLOBAL_COMMIT, and GLOBAL_ABORT state transitions.

• Stable Storage Write-Ahead Logging (30%): Synchronous append of state transitions to local WAL files before sending.

• Failure Injection & Log Recovery Test (20%): Simulates participant VOTE_ABORT and crash/reboot WAL recovery.

• Design Report & Documentation (10%): Well-structured documentation explaining blocking limits and recovery.

</details>

## Phương án thực hiện

Bản thực hiện dùng ba mã giao dịch 101, 102, 103 cho ba tình huống hủy, cam kết bình thường và cam kết khi P2 phải khởi động lại.

## Cài đặt và chạy chương trình

Trên Windows, giải nén nếu cần rồi nhấp đúp **Chay.cmd**. Đợi dòng **ĐẠT** rồi nhấn phím bất kỳ để đóng cửa sổ.

Chương trình tự chọn cổng trên máy cục bộ. Chỉ cần Python 3.10 trở lên, dùng thư viện chuẩn. Có thể chạy từ terminal trong thư mục bài bằng lệnh sau.

```sh
python main.py
```

Mỗi lần chạy sẽ ghi lại [nhật ký](ket-qua.txt). Cổng, mã tiến trình hoặc thứ tự sự kiện độc lập có thể khác lần chạy trong ảnh.

## Báo cáo thiết kế

`main.py` chứa hai vai trò Coordinator và Participant. `mang.py` tạo tiến trình, cấp cổng TCP và chuyển lời gọi XML-RPC. COORD phục vụ truy vấn quyết định trên một luồng riêng. Mỗi P chạy trong một tiến trình độc lập và có tệp WAL riêng.

1. **Bỏ phiếu.** COORD ghi START_2PC trước khi gửi VOTE_REQUEST. Thành viên kiểm tra cờ xung đột giả lập, ghi VOTE_COMMIT hoặc VOTE_ABORT rồi mới trả lời.
2. **Quyết định.** Chỉ khi nhận đủ ba phiếu đồng ý, COORD ghi GLOBAL_COMMIT. Chỉ một phiếu từ chối hay một thành viên không trả lời cũng dẫn tới GLOBAL_ABORT. Sau khi ghi bền vững, COORD phát quyết định. Mỗi thành viên ghi kết quả trước ACK.

Mỗi dòng WAL gồm mã giao dịch và trạng thái. Hàm `append` gọi `flush()` rồi `os.fsync()` trước khi cập nhật bộ nhớ và chuyển sang bước tiếp theo. Khi mở lại, chương trình đọc theo thứ tự và lấy trạng thái cuối của từng mã.

## Kịch bản phục hồi

| Giao dịch | Sự kiện | Trạng thái cuối ở cả bốn WAL |
|---|---|---|
| 101 | P3 phát hiện xung đột và bỏ phiếu hủy | GLOBAL_ABORT |
| 102 | Cả ba đồng ý | GLOBAL_COMMIT |
| 103 | P2 đồng ý rồi dừng trước khi nhận kết quả | GLOBAL_COMMIT sau khi khởi động lại |

Ở 103, P2 mới đọc thấy VOTE_COMMIT và hỏi lại COORD qua TCP. Phiếu đồng ý chưa phải quyết định cuối. Nếu bên điều phối chưa có quyết định, P2 phải đợi. Đây là hạn chế chặn của 2PC. Khi nhận lại cùng quyết định, P2 trả ACK và không ghi thêm dòng trùng. Chương trình xác minh mỗi tệp có đúng một dòng cam kết cho 103.

Bài mô phỏng trạng thái giao dịch, không dùng cơ sở dữ liệu thật. Mỗi lượt chạy có thư mục tạm riêng, P2 phục hồi từ chính tệp trước khi dừng trong lượt đó. Bốn nhật ký sau khi chạy được lưu ở [COORD](wal/COORD.wal), [P1](wal/P1.wal), [P2](wal/P2.wal) và [P3](wal/P3.wal).

## Minh chứng

Ảnh chụp đầu ra trực tiếp của `Chay.cmd --test` trong cửa sổ kiểm thử. Nội dung của lần chạy này được lưu trong `ket-qua.txt`.

![Kết quả kiểm thử](images/ket-qua.png)
