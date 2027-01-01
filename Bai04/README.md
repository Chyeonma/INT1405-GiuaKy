# Bài 04 · Bầu điều phối viên bằng Bully

**Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh**  
Khoa Công nghệ Thông tin 2 · INT1405 Hệ thống Phân tán

| Sinh viên | Mã sinh viên | Email trường | GitHub |
|---|---|---|---|
| Trần Bá Nhật | N23DCCN043 | n23dccn043@student.ptithcm.edu.vn | [Chyeonma](https://github.com/Chyeonma) |

## Thông tin mô tả bài tập

**Chương 04 · Tiến trình, luồng, loại trừ tương hỗ và bầu chọn**  
*Distributed Leader Election Simulator*

Mô phỏng bầu chọn điều phối viên trong hệ phân tán. Khi tiến trình đang điều phối bị dừng, các nút còn hoạt động phải tự phát hiện lỗi, tổ chức bầu chọn và thống nhất điều phối viên mới.

**Công nghệ và kiến trúc theo đề** · Python, Java hoặc Go. Dùng socket với nhiều luồng và 5 tiến trình P1–P5.

### Yêu cầu thực hiện

1. Khởi tạo năm nút có mã định danh khác nhau. P5 là điều phối viên đang hoạt động. Các nút trao đổi thông điệp qua socket.

2. Chọn **Bully hoặc Ring** và cài đặt đúng các trạng thái, quy tắc gửi, nhận và công bố kết quả của giao thức đã chọn.

3. Chủ động dừng P5. Các nút còn lại phải tự phát hiện hết thời gian chờ, khởi động bầu cử và xác nhận P4 trở thành điều phối viên mới.

4. In trình tự thông điệp, nút gửi, nút nhận và các thời điểm chờ hết hạn. Với Bully, thể hiện rõ `ELECTION`, `OK` và `COORDINATOR` như nhật ký mẫu.

5. Trong báo cáo, mô tả kiến trúc, phân tích số thông điệp và các tình huống biên khi phát hiện lỗi hoặc chờ kết quả.

### Sản phẩm cần nộp

Mã mô phỏng chạy được, nhật ký bầu cử trên console và báo cáo thiết kế kiến trúc **đúng 2 trang**.

Theo quy định nộp bài, kho mã nguồn cần có mô tả đề, hướng dẫn cài đặt và chạy, dữ liệu mẫu nếu có và ảnh chụp chương trình đã chạy.

### Tiêu chí chấm điểm

Điểm tối đa của bài là 10 điểm.

- 40% giao thức Bully, 30% phát hiện lỗi và bầu lại.
- 20% nhật ký ELECTION, OK, COORDINATOR và 10% báo cáo thiết kế.

**Nguồn đề** · Bài giảng 04, trang PDF 36–37. Bảng `distributed_systems_lab_assignments.xlsx`, tab `Group 2 - Midterm Exam Labs`, dòng 5.

<details>
<summary>Nguyên văn yêu cầu và tiêu chí chấm trong bảng giao bài</summary>

**Lecture**

Lecture 04

**Lab Assignment Title**

Distributed Leader Election Simulator

**Language / Stack**

Python, Java, or Go (Multi-threaded Sockets)

**Architecture & Core Technical Task**

5 socket processes (P1..P5) implementing Bully or Ring election with coordinator crash injection (P5 terminated).

**Key Deliverables**

Executable simulator code, console election trace log, 2-page architectural design report.

**Full Grading Rubric Summary**

• Election Protocol Logic (40%): Correct Bully Algorithm or Ring Election message state machine.

• Automated Failure Detection (30%): Timeout detection upon coordinator P5 crash and automatic re-election of P4.

• Execution Trace Output (20%): Clear console trace showing ELECTION, OK, and COORDINATOR messages.

• Design Report (10%): 2-page architectural design report covering message complexity and edge cases.

</details>

## Phương án thực hiện

Bản thực hiện chọn **Bully** và socket UDP. P2 có thời hạn chờ ngắn hơn để minh họa việc khởi xướng bầu cử. Xem [báo cáo thiết kế 2 trang](Bao-cao-thiet-ke.pdf).

## Cài đặt và chạy chương trình

Trên Windows, giải nén nếu cần rồi nhấp đúp **Chay.cmd**. Đợi dòng **ĐẠT** rồi nhấn phím bất kỳ để đóng cửa sổ.

Chương trình tự chọn cổng trên máy cục bộ. Chỉ cần Python 3.10 trở lên, dùng thư viện chuẩn. Có thể chạy từ terminal trong thư mục bài bằng lệnh sau.

```sh
python main.py
```

Mỗi lần chạy sẽ ghi lại [nhật ký](ket-qua.txt). Cổng, mã tiến trình hoặc thứ tự sự kiện độc lập có thể khác lần chạy trong ảnh.

## Cách hoạt động

Mỗi nút có một socket UDP, một luồng nhận và một hàng đợi cục bộ. Các địa chỉ được thiết lập khi khởi động. Tiến trình điều khiển dừng P5 sau khi cả bốn nút còn lại đã nhận được nhịp tim. Không có lệnh chỉ định P4 làm điều phối viên.

| Bước | Diễn biến mong đợi |
|---|---|
| TIMEOUT | P2 chờ 0,6 giây mà không thấy nhịp tim. Các nút khác chờ 1,7 giây |
| ELECTION | P2 gửi cho P3, P4, P5. Nút nhận có ID cao hơn sẽ tự bầu nếu chưa tham gia |
| OK | P3 và P4 trả lời. Sau OK, nút khởi xướng chuyển sang chờ công bố |
| COORDINATOR | P4 không nhận được OK từ P5 trong 0,45 giây nên công bố mình là leader |
| Đối chiếu | P1, P2 và P3 cùng xác nhận P4. Tiến trình P5 thực sự đã dừng |

Nếu quá 1,6 giây sau OK mà chưa nhận công bố, nút khởi động lại bầu cử. Sự kiện được xếp theo đồng hồ hiệu năng của cùng máy để đọc đúng trình tự. Bài thử chỉ xét một lỗi dừng. Khi mạng bị phân vùng, hai nhóm có thể tạm thời tự bầu riêng.

## Minh chứng

Ảnh chụp đầu ra trực tiếp của `Chay.cmd --test` trong cửa sổ kiểm thử. Nội dung của lần chạy này được lưu trong `ket-qua.txt`.

![Kết quả kiểm thử](images/ket-qua.png)
