# Bài 08 · Đồng bộ kho khóa–giá trị

**Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh**  
Khoa Công nghệ Thông tin 2 · INT1405 Hệ thống Phân tán

| Sinh viên | Mã sinh viên | Email trường | GitHub |
|---|---|---|---|
| Trần Bá Nhật | N23DCCN043 | n23dccn043@student.ptithcm.edu.vn | [Chyeonma](https://github.com/Chyeonma) |

## Thông tin mô tả bài tập

**Chương 08 · Giao thức nhất quán, quản lý bản sao và hệ thống quorum**  
*Distributed Gossip & Quorum KV Store Simulator*

Xây dựng kho khóa–giá trị phân tán kết hợp bỏ phiếu Gifford với giao thức đồng bộ hai chiều Push–Pull Anti-Entropy. Chứng minh các bản sao hội tụ sau thao tác ghi và sau thao tác xóa.

**Công nghệ và kiến trúc theo đề** · Python, Java hoặc Go. Dùng 5 tiến trình máy chủ S1–S5 giao tiếp qua socket TCP hoặc UDP và một proxy nhận yêu cầu từ khách.

### Yêu cầu thực hiện

1. Mỗi máy chủ lưu trạng thái theo khóa, gồm giá trị, số phiên bản và cờ xóa. Bài giảng ký hiệu `key → {value, version_number, is_tombstone}`.

2. Cho phép cấu hình ngưỡng đọc NR và ghi NW. Kiểm tra `NR + NW > N` và `NW > N/2`. Proxy cần đủ số phản hồi theo ngưỡng. Khi đọc, chọn mục có số phiên bản cao nhất trong các phản hồi.

3. Cứ **2 giây**, mỗi bản sao chọn ngẫu nhiên một nút khác, gửi trạng thái của mình và nhận trạng thái từ nút kia. Gộp dữ liệu theo phiên bản mới hơn ở cả hai phía.

4. Khi xóa, ghi dấu xóa (tombstone hay death certificate) với `is_tombstone` được bật và phiên bản mới hơn. Truyền dấu xóa qua gossip để bản sao chậm không khôi phục lại giá trị đã xóa.

5. Ghi lại một lần ghi đủ quorum khi vài nút còn thiếu dữ liệu, các lượt trao đổi đưa cả năm nút về cùng phiên bản, sau đó xóa khóa và kiểm tra cả năm nút đều nhận dấu xóa.

### Sản phẩm cần nộp

Mã máy chủ bản sao và proxy, nhật ký hội tụ sau ghi và xóa, báo cáo kiến trúc giải thích cách chọn phiên bản, đồng bộ và giữ dấu xóa.

Theo quy định nộp bài, kho mã nguồn cần có mô tả đề, hướng dẫn cài đặt và chạy, dữ liệu mẫu nếu có và ảnh chụp chương trình đã chạy.

### Tiêu chí chấm điểm

Điểm tối đa của bài là 10 điểm.

- 35% quorum, 30% đồng bộ Push–Pull mỗi 2 giây.
- 25% xóa bằng tombstone, 10% giải thích thiết kế và hội tụ.

**Nguồn đề** · Bài giảng 08, trang PDF 41–43. Bảng `distributed_systems_lab_assignments.xlsx`, tab `Group 2 - Midterm Exam Labs`, dòng 7.

<details>
<summary>Nguyên văn yêu cầu và tiêu chí chấm trong bảng giao bài</summary>

**Lecture**

Lecture 08

**Lab Assignment Title**

Distributed Gossip & Quorum KV Store Simulator

**Language / Stack**

Python, Java, or Go (TCP/UDP Sockets)

**Architecture & Core Technical Task**

5 replica servers (S1..S5) combining Gifford Quorums (NR, NW), 2s Push-Pull Anti-Entropy gossip, and Tombstones.

**Key Deliverables**

Replica & proxy code, anti-entropy convergence & tombstone trace logs, design report.

**Full Grading Rubric Summary**

• Gifford Quorum Voting Implementation (35%): Configurable NR/NW thresholds and highest-version read resolution.

• Anti-Entropy Sync Logic (30%): Periodic 2-second Push-Pull gossip synchronization between random peers.

• Tombstone Handling (25%): Death Certificates (is_tombstone) for reliable distributed key deletions.

• Documentation (10%): Clear code comments and architectural summary of convergence behavior.

</details>

## Phương án thực hiện

Bản thực hiện dùng TCP, R = W = 3 mặc định. Trường `version` trong mã tương ứng với `version_number`. Chữ T trong nhật ký biểu thị dấu xóa.

## Cài đặt và chạy chương trình

Trên Windows, giải nén nếu cần rồi nhấp đúp **Chay.cmd**. Đợi dòng **ĐẠT** rồi nhấn phím bất kỳ để đóng cửa sổ.

Chương trình tự chọn cổng trên máy cục bộ. Chỉ cần Python 3.10 trở lên, dùng thư viện chuẩn. Có thể chạy từ terminal trong thư mục bài bằng lệnh sau.

```sh
python main.py
```

Mỗi lần chạy sẽ ghi lại [nhật ký](ket-qua.txt). Cổng, mã tiến trình hoặc thứ tự sự kiện độc lập có thể khác lần chạy trong ảnh.

## Báo cáo thiết kế

Mỗi máy chủ có từ điển riêng. Một mục gồm `value`, `version` và `is_tombstone`. Proxy trong `main.py` cấp phiên bản tăng dần cho một luồng ghi. Các máy chủ gọi nhau qua XML-RPC trong `mang.py`. Khóa cục bộ bảo vệ thao tác gộp dữ liệu. Không giữ khóa trong lúc đợi mạng.

- **Quorum.** Mặc định R = W = 3. Cần 1 ≤ R, W ≤ 5, R + W > 5 và 2W > 5. Lần ghi lấy W xác nhận. Lần đọc đi từ S5 ngược về S1 và chọn phiên bản cao nhất trong R phản hồi.
- **Push–Pull.** Một luồng nền ở mỗi nút chọn ngẫu nhiên một nút khác. Nút gửi đẩy trạng thái, nút nhận giữ phiên bản mới hơn rồi trả lại trạng thái đã gộp. Nút gửi tiếp nhận những gì nó còn thiếu. Hạt giống cố định giúp lặp lại ví dụ.
- **Xóa.** Ghi bản đánh dấu có phiên bản cao hơn thay vì bỏ hẳn khóa. Khi đọc thấy bản mới nhất đã bị xóa, proxy trả về `None`. Trong mô phỏng, dấu xóa được giữ suốt lượt chạy.

## Đọc nhật ký

| Thời điểm | Quan sát với R = W = 3 |
|---|---|
| Ghi user1 | S1–S3 xác nhận v1, đọc [0, 0, 1] vẫn chọn v1 |
| Sau gossip | Năm bản sao đều có v1 |
| Xóa user1 | Ba nút ghi v2T. Kết quả đọc là None |
| Sau đồng bộ | Cả năm đều có v2T. S5 từ chối v1 đến muộn |

Đổi ngưỡng trong terminal bằng `python main.py --nr 2 --nw 4`. Cặp `--nr 2 --nw 3` bị từ chối do tổng bằng 5. Ký hiệu T trong nhật ký chỉ dấu xóa. Phép thử chờ tối đa 25 giây cho mỗi lần hội tụ. Bài này không xử lý nhiều proxy ghi đồng thời hay thu gom dấu xóa.

## Minh chứng

Ảnh chụp đầu ra trực tiếp của `Chay.cmd --test` trong cửa sổ kiểm thử. Nội dung của lần chạy này được lưu trong `ket-qua.txt`.

![Kết quả kiểm thử](images/ket-qua.png)
