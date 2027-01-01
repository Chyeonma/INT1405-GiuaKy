# Bài 10 · Quản lý khóa nhóm và phân quyền ABAC

**Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh**  
Khoa Công nghệ Thông tin 2 · INT1405 Hệ thống Phân tán

| Sinh viên | Mã sinh viên | Email trường | GitHub |
|---|---|---|---|
| Trần Bá Nhật | N23DCCN043 | n23dccn043@student.ptithcm.edu.vn | [Chyeonma](https://github.com/Chyeonma) |

## Thông tin mô tả bài tập

**Chương 10 · Cơ chế bảo mật, quản lý và thực hành**  
*Secure Group Multicast & ABAC Policy Simulator*

Mô phỏng phát tin an toàn cho nhóm có thành viên thay đổi. Máy chủ khóa quản lý cây LKH nhị phân, cập nhật khóa khi thành viên vào hoặc rời nhóm và áp dụng chính sách truy cập dựa trên thuộc tính (ABAC) trước khi phát tin.

**Công nghệ và kiến trúc theo đề** · Python, Java hoặc Go. Một máy chủ khóa và 8 máy khách kết nối bằng socket TCP. Mã hóa tin nhóm và bảo vệ các khóa cập nhật bằng thư viện mật mã.

### Yêu cầu thực hiện

1. Quản lý mã thành viên, vị trí lá và các khóa bọc khóa (KEK) trên cây. Mỗi khách giữ khóa lá, các KEK dọc đường từ lá tới gốc và khóa nhóm hiện tại ở gốc. Máy chủ cung cấp thao tác Join, Leave và phát thông điệp.

2. Khi thành viên vào hoặc rời nhóm, đổi các khóa trên đường bị ảnh hưởng với số khối cập nhật `O(log N)`. Theo định dạng trong slide, phần đầu có `MSG_TYPE` (JOIN hoặc LEAVE) và `REKEY_NODE_ID`. Phần dữ liệu gồm các khối `{Node_ID, New_KEK}` được mã hóa bằng khóa của cây con. Khách nhận đúng khối theo khóa đang giữ rồi cập nhật các khóa trên đường tới gốc.

3. Mã hóa và giải mã tin multicast bằng **AES-256-GCM** với khóa gốc đang có hiệu lực. Thể hiện số khối đổi khóa và kết quả nhận tin của các thành viên.

4. Kiểm tra ABAC theo chủ thể, hành động và thời gian. Quy tắc minh họa của bài giảng cho phép vai trò Publisher phát tin từ 08:00 đến 18:00, tính cả hai mốc. Thử cả trường hợp cho phép và từ chối.

5. Kiểm chứng riêng hai tình huống trong danh sách của bài giảng. Người mới vào không đọc được tin đã gửi trước khi tham gia. Người đã rời không đọc được tin gửi sau khi rời. Các thành viên còn quyền vẫn nhận được tin.

### Sản phẩm cần nộp

Mã máy chủ khóa và máy khách, nhật ký Join/Leave và đổi khóa, kết quả kiểm tra quyền đọc tin cũ và mới, báo cáo thiết kế kèm danh sách kiểm tra ABAC.

Theo quy định nộp bài, kho mã nguồn cần có mô tả đề, hướng dẫn cài đặt và chạy, dữ liệu mẫu nếu có và ảnh chụp chương trình đã chạy.

### Tiêu chí chấm điểm

Điểm tối đa của bài là 10 điểm.

- 35% cây LKH và đổi khóa, 30% mã hóa và giải mã tin nhóm.
- 25% đánh giá ABAC, 10% thiết kế và danh sách kiểm tra.

**Nguồn đề** · Bài giảng 10, trang PDF 41–45. Bảng `distributed_systems_lab_assignments.xlsx`, tab `Group 2 - Midterm Exam Labs`, dòng 9.

<details>
<summary>Nguyên văn yêu cầu và tiêu chí chấm trong bảng giao bài</summary>

**Lecture**

Lecture 10

**Lab Assignment Title**

Secure Group Multicast & ABAC Policy Simulator

**Language / Stack**

Python, Java, or Go (Sockets + AES-GCM)

**Architecture & Core Technical Task**

Key Controller managing LKH binary tree across 8 multicast clients (O(log N) Join/Leave), AES-256-GCM, and ABAC engine.

**Key Deliverables**

Key Server & client code, forward/backward secrecy verification trace, design report.

**Full Grading Rubric Summary**

• LKH Binary Tree & Rekeying Logic (35%): Implements O(log N) Join (Forward Secrecy) and Leave (Backward Secrecy) rekeying.

• AES Multicast Encryption & Decryption (30%): Encrypts multicast payloads using AES-256-GCM with active root group key.

• ABAC Policy Engine Evaluation (25%): Enforces Subject, Action, and Time attributes before dispatching messages.

• Code Structure & Design Report (10%): Clean socket/tree implementation and verification checklist report.

</details>

## Phương án thực hiện

Bản thực hiện cho C8 vào rồi C7 rời. Máy chủ nhận loại thao tác qua RPC `join` hoặc `leave`, sau đó gửi các khối `REKEY` theo cặp ID con–cha. Tin nhóm được chuyển qua từng kết nối TCP.

## Cài đặt và chạy chương trình

Trên Windows, giải nén nếu cần rồi nhấp đúp **Chay.cmd**. Đợi dòng **ĐẠT** rồi nhấn phím bất kỳ để đóng cửa sổ.

Chương trình tự chọn cổng trên máy cục bộ. Cần Python 3.10 trở lên và thư viện `cryptography`. Máy đã có sẵn thư viện thì không cần cài. Nếu chuyển sang máy khác thiếu thư viện, chạy `python -m pip install -r requirements.txt` một lần trước khi mở bài. Có thể chạy từ terminal trong thư mục bài bằng lệnh sau.

```sh
python main.py
```

Mỗi lần chạy sẽ ghi lại [nhật ký](ket-qua.txt). Cổng, mã tiến trình hoặc thứ tự sự kiện độc lập có thể khác lần chạy trong ảnh.

## Báo cáo thiết kế

```text
                         1 (khóa nhóm)
                  /                       \
                2                           3
           /         \                 /         \
          4           5               6           7
        /   \       /   \           /   \       /   \
       8     9    10    11         12   13     14   15
       C1    C2   C3    C4         C5   C6     C7   C8
```

Máy chủ giữ khóa từng nút và số thành viên hoạt động của từng cây con. Mỗi khách giữ khóa lá cùng các khóa trên đường tới gốc. C8 chờ ngoài nhóm nên chỉ được cấp khóa lá. Các thao tác vào nhóm, rời nhóm và phát tin đi qua API XML-RPC trong `mang.py`. Tám khách kết nối TCP tới máy chủ và nhận cùng một bản mã. Đây là multicast ở tầng ứng dụng.

### Đổi khóa từ lá lên gốc

Khi C8 vào hoặc C7 rời, máy chủ thay khóa của các nút 7, 3, 1. Với mỗi nút, `MSG_TYPE` cho biết JOIN hay LEAVE và `REKEY_NODE_ID` là ID nút cha cần đổi khóa. Mỗi khối trong `blocks` chứa ID nút con (`Node_ID`) và khóa mới của cha (`New_KEK`) được mã hóa bằng khóa của nút con. AES-GCM xác thực cả loại thao tác và cặp ID con–cha. Khách chọn khối theo ID của khóa đang giữ rồi xử lý từ dưới lên để dùng khóa vừa nhận cho tầng kế tiếp.

- **JOIN C8** tạo 6 khối cho ba tầng. Khách mới đọc được tin tiếp theo nhưng không đọc được tin trước khi vào.
- **LEAVE C7** tạo 5 khối. Tầng đầu chỉ cần bọc cho C8 do nhánh C7 đã trống. C7 vẫn kết nối để kiểm thử, nhưng không đọc được tin sau khi rời.

Với cây cao h, một lần đổi khóa thay h khóa và tạo tối đa 2h khối. Số khối mã hóa tăng theo O(log N). Việc chuyển cùng gói qua từng kết nối TCP vẫn cần O(N) lần gửi. Tin dùng khóa gốc, nonce mới 12 byte và xác thực GCM.

### Chính sách phát tin

Chỉ thành viên đang hoạt động, có vai trò Publisher, yêu cầu hành động `publish` từ 08:00 đến 18:00 mới được gửi. Giờ là dữ liệu thử do máy chủ đặt. Vai trò lấy từ bảng phía máy chủ.

| Tình huống | Kỳ vọng |
|---|---|
| C2 là Reader, gửi lúc 10:00 | DENY |
| C1 yêu cầu delete lúc 10:00 | DENY |
| C1 gửi lúc 19:00 | DENY |
| C1 gửi đúng 08:00 hoặc 18:00 | ALLOW cả hai |

Chương trình kiểm tra tập người nhận sau từng lần phát. Nhóm ban đầu gồm C1–C7, sau JOIN có đủ 8 người, sau LEAVE còn 7 người và không có C7. Mô hình dùng 8 danh tính cố định, một lượt vào và một lượt rời.

## Minh chứng

Ảnh chụp đầu ra trực tiếp của `Chay.cmd --test` trong cửa sổ kiểm thử. Nội dung của lần chạy này được lưu trong `ket-qua.txt`.

![Kết quả kiểm thử](images/ket-qua.png)
