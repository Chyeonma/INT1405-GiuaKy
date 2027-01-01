# Bài 09 · Xác thực KDC và RPC bảo mật

**Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh**  
Khoa Công nghệ Thông tin 2 · INT1405 Hệ thống Phân tán

| Sinh viên | Mã sinh viên | Email trường | GitHub |
|---|---|---|---|
| Trần Bá Nhật | N23DCCN043 | n23dccn043@student.ptithcm.edu.vn | [Chyeonma](https://github.com/Chyeonma) |

## Thông tin mô tả bài tập

**Chương 09 · An toàn trong hệ thống phân tán, khái niệm và thiết kế**  
*Secure RPC & KDC Authentication Proxy Simulator*

Mô phỏng một kênh RPC được xác thực nhờ trung tâm phân phối khóa (KDC). Máy khách và máy chủ tài nguyên thiết lập khóa phiên, bảo vệ nội dung lời gọi và phát hiện yêu cầu được gửi lại.

**Công nghệ và kiến trúc theo đề** · Python, Java hoặc Go với socket và thư viện mật mã. Tạo ba tiến trình riêng cho KDC, ứng dụng khách A và máy chủ tài nguyên B.

### Yêu cầu thực hiện

1. Thực hiện quy trình cấp vé Needham–Schroeder dùng khóa đối xứng. A yêu cầu phiên liên lạc với B, KDC tạo khóa phiên `K_AB` và vé cho B. A kiểm tra phản hồi rồi chuyển vé đến B.

2. Dùng nonce để đối chiếu yêu cầu và phản hồi, thực hiện thử thách giữa A và B và chỉ cho phép gọi dịch vụ khi đã xác nhận phiên.

3. Mã hóa nội dung RPC bằng AES-CBC với khóa phiên. Gắn và kiểm tra thẻ HMAC-SHA256 để phát hiện dữ liệu không toàn vẹn trong các thông điệp RPC.

4. Kiểm tra nonce của từng yêu cầu. Minh họa một lời gọi hợp lệ và việc máy chủ từ chối thực hiện lần nữa khi nhận lại cùng yêu cầu.

5. Ghi nhật ký cấp vé, xác nhận phiên, gửi lời gọi đã mã hóa, kết quả kiểm tra HMAC và số lần thao tác thực sự được thực hiện.

### Sản phẩm cần nộp

Mã mô phỏng ba tiến trình, nhật ký RPC được mã hóa và xác thực, báo cáo giải thích quy trình cấp khóa, vai trò của HMAC và cách kiểm soát yêu cầu trùng.

Theo quy định nộp bài, kho mã nguồn cần có mô tả đề, hướng dẫn cài đặt và chạy, dữ liệu mẫu nếu có và ảnh chụp chương trình đã chạy.

### Tiêu chí chấm điểm

Điểm tối đa của bài là 10 điểm.

- 35% bắt tay và vé KDC, 30% AES-CBC cùng HMAC-SHA256.
- 25% chống thực thi trùng bằng nonce, 10% cấu trúc mã và báo cáo.

**Nguồn đề** · Bài giảng 09, trang PDF 45–46. Bảng `distributed_systems_lab_assignments.xlsx`, tab `Group 2 - Midterm Exam Labs`, dòng 8.

<details>
<summary>Nguyên văn yêu cầu và tiêu chí chấm trong bảng giao bài</summary>

**Lecture**

Lecture 09

**Lab Assignment Title**

Secure RPC & KDC Authentication Proxy Simulator

**Language / Stack**

Python, Java, or Go (Sockets + Crypto)

**Architecture & Core Technical Task**

3 socket processes (KDC Daemon, Client, Secure Server) using Needham-Schroeder tickets, AES-CBC, HMAC-SHA256, and Nonces.

**Key Deliverables**

3-process simulator code, encrypted/authenticated RPC trace log, security report.

**Full Grading Rubric Summary**

• KDC Handshake & Ticket Generation (35%): Implements Needham-Schroeder ticket granting sequence and session key K_AB.

• AES Encryption & HMAC Channel Security (30%): Encrypts RPC payloads with AES-CBC and attaches HMAC-SHA256 integrity tags.

• Nonce Replay Mitigation (25%): Enforces nonce verification to detect and reject replayed RPC packets.

• Documentation & Code Structure (10%): Clean modular cryptographic code and security design report.

</details>

## Phương án thực hiện

Bản thực hiện dùng thư viện `cryptography` và gửi cùng yêu cầu `Write(500)` hai lần trong một phiên. Kết quả được đối chiếu bằng bộ đếm ghi.

## Cài đặt và chạy chương trình

Trên Windows, giải nén nếu cần rồi nhấp đúp **Chay.cmd**. Đợi dòng **ĐẠT** rồi nhấn phím bất kỳ để đóng cửa sổ.

Chương trình tự chọn cổng trên máy cục bộ. Cần Python 3.10 trở lên và thư viện `cryptography`. Máy đã có sẵn thư viện thì không cần cài. Nếu chuyển sang máy khác thiếu thư viện, chạy `python -m pip install -r requirements.txt` một lần trước khi mở bài. Có thể chạy từ terminal trong thư mục bài bằng lệnh sau.

```sh
python main.py
```

Mỗi lần chạy sẽ ghi lại [nhật ký](ket-qua.txt). Cổng, mã tiến trình hoặc thứ tự sự kiện độc lập có thể khác lần chạy trong ảnh.

## Báo cáo thiết kế

A chạy trong tiến trình chính. `mang.py` mở hai máy chủ XML-RPC qua TCP cho KDC và B. Để minh họa việc cấp khóa ban đầu, chương trình tạo hai bí mật dài hạn ngẫu nhiên khi khởi động. KDC có cả hai bí mật. Dịch vụ B chỉ nhận bí mật của B. Các giá trị khóa được giữ trong bộ nhớ, không in ra nhật ký.

| Bước | Thông điệp |
|---|---|
| 1. A → KDC | A mã hóa danh tính A, B và số ngẫu nhiên R_A bằng bí mật của A, kèm HMAC để KDC kiểm tra |
| 2. KDC → A | Phản hồi được bảo vệ bằng bí mật của A, chứa R_A, B, khóa phiên K_AB và vé chỉ B mở được |
| 3. A → B | A kiểm tra R_A và tên B, chuyển nguyên vé cho B |
| 4. B → A | B kiểm tra vé, lấy K_AB và gửi thử thách R_B dưới khóa phiên |
| 5. A → B | A gửi lại R_B − 1 dưới khóa phiên. B kiểm tra trước khi mở phiên. A kiểm tra HMAC và R_B trong phản hồi xác nhận của B |

### Bảo vệ yêu cầu và phản hồi

Hàm `seal` chia 64 byte ngẫu nhiên thành khóa AES 32 byte và khóa HMAC 32 byte. Dữ liệu JSON được đệm PKCS7. Mỗi lần mã hóa dùng IV mới 16 byte. HMAC bao phủ nhãn mục đích, IV và bản mã. `unseal` kiểm tra thẻ bằng `compare_digest` trước khi giải mã. Các nhãn phân biệt vé, thử thách, yêu cầu và phản hồi.

A gọi `Write(500)` với một nonce riêng. B xác thực yêu cầu rồi kiểm tra tập nonce đã dùng trong phiên. Phản hồi cũng được bảo vệ và chứa nonce của yêu cầu để A đối chiếu.

| Kiểm tra | Kết quả |
|---|---|
| Phiên đã xác nhận, nonce mới | OK, bộ đếm ghi bằng 1 |
| Nhận lại cùng yêu cầu | DUPLICATE, bộ đếm vẫn bằng 1 |

HMAC xác nhận tính toàn vẹn của dữ liệu. Phát hiện cùng yêu cầu đã xử lý là nhiệm vụ của tập nonce. Ví dụ chỉ chạy một phiên trên máy cục bộ. Khóa và lịch sử nonce không được lưu sau khi dừng. Đây là bài mô phỏng, không dùng cho dữ liệu thật.

## Minh chứng

Ảnh chụp đầu ra trực tiếp của `Chay.cmd --test` trong cửa sổ kiểm thử. Nội dung của lần chạy này được lưu trong `ket-qua.txt`.

![Kết quả kiểm thử](images/ket-qua.png)
