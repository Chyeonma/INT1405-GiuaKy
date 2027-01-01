# INT1405 · Bài tập giữa kỳ

**Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh**  
Khoa Công nghệ Thông tin 2 · INT1405 Hệ thống Phân tán

| Sinh viên | Mã sinh viên | Email trường | GitHub |
|---|---|---|---|
| Trần Bá Nhật | N23DCCN043 | n23dccn043@student.ptithcm.edu.vn | [Chyeonma](https://github.com/Chyeonma) |

## Danh sách bài tập

Chọn tên bài để xem mô tả đề, yêu cầu kỹ thuật, sản phẩm cần nộp và thang điểm. Mỗi bài có hướng dẫn chạy, giải thích cách làm và ảnh minh chứng riêng.

| Chương | Bài tập | Nội dung chương | Nhật ký |
|---|---|---|---|
| 04 | [Bầu điều phối viên bằng Bully](Bai04/README.md) | Tiến trình, luồng, loại trừ tương hỗ và bầu chọn | [Kết quả](Bai04/ket-qua.txt) |
| 05 | [Cam kết hai pha và phục hồi WAL](Bai05/README.md) | Quản lý giao dịch, điều khiển đồng thời, phục hồi và chịu lỗi | [Kết quả](Bai05/ket-qua.txt) |
| 08 | [Đồng bộ kho khóa–giá trị](Bai08/README.md) | Giao thức nhất quán, quản lý bản sao và hệ thống quorum | [Kết quả](Bai08/ket-qua.txt) |
| 09 | [Xác thực KDC và RPC bảo mật](Bai09/README.md) | An toàn trong hệ thống phân tán, khái niệm và thiết kế | [Kết quả](Bai09/ket-qua.txt) |
| 10 | [Quản lý khóa nhóm và phân quyền ABAC](Bai10/README.md) | Cơ chế bảo mật, quản lý và thực hành | [Kết quả](Bai10/ket-qua.txt) |
| 11 | [Dịch vụ quản lý đơn hàng](Bai11/README.md) | Dịch vụ web phân tán và kiến trúc hướng dịch vụ | [Kết quả](Bai11/ket-qua.txt) |

## Cách xem và chạy

Để xem ngoại tuyến, mở [Xem-bai.html](Xem-bai.html) trong trình duyệt. Tab **Đề bài** trình bày nhiệm vụ của từng chương. Tab **Cách làm** hướng dẫn chạy và giải thích phần thực hiện.

Trên Windows, giải nén nếu cần, mở thư mục bài và nhấp đúp **Chay.cmd**. Có thể mở terminal tại thư mục đó và chạy `python main.py` bằng Python 3.10 trở lên. Nhật ký của lần chạy mới được lưu trong `ket-qua.txt`.

Bài 04, 05 và 08 chỉ dùng thư viện chuẩn. Bài 09, 10 cần `cryptography`. Nếu thiếu, chạy `python -m pip install -r requirements.txt` tại thư mục bài. Bài 11 mở giao diện web và dùng thư viện kèm trong `thu-vien.zip`.

## Tài liệu kèm theo

- **Bài 04** · [Báo cáo thiết kế hai trang](Bai04/Bao-cao-thiet-ke.pdf)
- **Bài 05** · Nhật ký [COORD](Bai05/wal/COORD.wal), [P1](Bai05/wal/P1.wal), [P2](Bai05/wal/P2.wal) và [P3](Bai05/wal/P3.wal)
- **Bài 11** · [Hợp đồng OpenAPI 3.0.3](Bai11/openapi.yaml)

## Đọc minh chứng

Ảnh nhật ký chụp trong Edge khi cửa sổ kiểm thử hiển thị trực tiếp đầu ra của `Chay.cmd --test`. Cửa sổ lệnh trên Windows có thể khác kiểu chữ và màu. Bài 11 có thêm hai ảnh chụp trực tiếp trang quản lý đơn. Bài 04 có báo cáo PDF riêng. Các bài khác trình bày thiết kế trong README.

Nguồn phân nhóm bài tập là tab `Group 2 - Midterm Exam Labs` trong `distributed_systems_lab_assignments.xlsx`. Bài giảng và bảng giao bài được đối chiếu riêng trong README của từng chương.
