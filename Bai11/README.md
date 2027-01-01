# Bài 11 · Dịch vụ quản lý đơn hàng

**Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh**  
Khoa Công nghệ Thông tin 2 · INT1405 Hệ thống Phân tán

| Sinh viên | Mã sinh viên | Email trường | GitHub |
|---|---|---|---|
| Trần Bá Nhật | N23DCCN043 | n23dccn043@student.ptithcm.edu.vn | [Chyeonma](https://github.com/Chyeonma) |

## Thông tin mô tả bài tập

**Chương 11 · Dịch vụ web phân tán và kiến trúc hướng dịch vụ**  
*RESTful Order Management & OpenAPI Simulator*

Xây dựng dịch vụ REST quản lý đơn hàng ở mức 2 trở lên theo mô hình Richardson. API phải dùng đúng phương thức và mã HTTP, cung cấp liên kết cho các chuyển trạng thái hợp lệ, kiểm tra JWT và có hợp đồng OpenAPI 3.0.

**Công nghệ và kiến trúc theo đề** · Chọn Python với Flask hoặc FastAPI, Java với Spring Boot, hoặc Go với Gin.

### Yêu cầu thực hiện

1. Dùng tài nguyên `/api/v1/orders` cho danh sách và tạo đơn. Ánh xạ GET, POST, PUT, DELETE đúng ngữ nghĩa cho tập đơn và từng đơn theo mã.

2. Trả mã HTTP theo kết quả thao tác. Bao gồm 200 OK, 201 Created, 400 Bad Request, 404 Not Found và 409 Conflict. Cho thấy một thao tác không được phép ở trạng thái hiện tại, chẳng hạn xóa đơn đã thanh toán.

3. Thêm bộ lọc xác thực Bearer JWT. Kiểm tra token trước khi xử lý và trả 401 Unauthorized khi yêu cầu không có token hợp lệ.

4. Đưa các liên kết HATEOAS vào trường `_links` trong phản hồi. Theo từng trạng thái đơn, chỉ ra thao tác thanh toán (Pay), hủy (Cancel) hoặc giao hàng (Ship) nào còn hợp lệ.

5. Xuất hợp đồng **OpenAPI 3.0 định dạng YAML**. Tài liệu phải mô tả đường dẫn, phương thức, xác thực, dữ liệu gửi và phản hồi. Ghi nhật ký các yêu cầu HTTP thành công và lỗi.

### Sản phẩm cần nộp

Mã dịch vụ REST, tệp YAML OpenAPI 3.0 hợp lệ, tài liệu API và nhật ký thực thi HTTP thể hiện mã trạng thái, xác thực cùng chuyển trạng thái đơn.

Theo quy định nộp bài, kho mã nguồn cần có mô tả đề, hướng dẫn cài đặt và chạy, dữ liệu mẫu nếu có và ảnh chụp chương trình đã chạy.

### Tiêu chí chấm điểm

Điểm tối đa của bài là 10 điểm.

- 35% tài nguyên và phương thức HTTP, 25% liên kết HATEOAS.
- 25% JWT và xử lý lỗi, 15% OpenAPI cùng hướng dẫn.

**Nguồn đề** · Bài giảng 11, trang PDF 43–44. Bảng `distributed_systems_lab_assignments.xlsx`, tab `Group 2 - Midterm Exam Labs`, dòng 10.

<details>
<summary>Nguyên văn yêu cầu và tiêu chí chấm trong bảng giao bài</summary>

**Lecture**

Lecture 11

**Lab Assignment Title**

RESTful Order Management & OpenAPI Simulator

**Language / Stack**

Python (Flask/FastAPI), Java (Spring Boot), or Go (Gin)

**Architecture & Core Technical Task**

Richardson Level 2+ REST service (/api/v1/orders) with HTTP status codes, HATEOAS _links, JWT auth, and OpenAPI 3.0 YAML.

**Key Deliverables**

REST service code, OpenAPI 3.0 YAML spec, HTTP execution trace log.

**Full Grading Rubric Summary**

• RESTful Resource Design & HTTP Verb Semantics (35%): Maps GET, POST, PUT, DELETE on /api/v1/orders with proper 2xx/4xx status codes.

• HATEOAS Hypermedia Links & State Transitions (25%): Embeds _links in responses for valid order transitions (Pay, Cancel, Ship).

• JWT Authentication Filter & Error Handling (25%): Validates Bearer JWT tokens and enforces 401/409 conflict handling.

• OpenAPI 3.0 Contract Specification & Documentation (15%): Exports valid OpenAPI 3.0 YAML contract and clear API documentation.

</details>

## Phương án thực hiện

Bản thực hiện dùng Flask, PyJWT và [hợp đồng OpenAPI 3.0.3](openapi.yaml). Có 17 yêu cầu tự động và trang thao tác thử trên trình duyệt.

## Cài đặt và chạy chương trình

Trên Windows, giải nén nếu cần rồi nhấp đúp **Chay.cmd**. Sau khi tự kiểm thử, ứng dụng mở trình duyệt. Nếu trang không tự mở, sao chép địa chỉ hiện trong cửa sổ lệnh.

Chương trình tự chọn cổng trên máy cục bộ. Cần Python 3.10 trở lên. Đã kèm các gói Python trong `thu-vien.zip`. Giữ nguyên tệp này để chạy ngoại tuyến. Có thể chạy từ terminal trong thư mục bài bằng lệnh sau.

```sh
python main.py
```

Mỗi lần chạy sẽ ghi lại [nhật ký](ket-qua.txt). Dùng `python main.py --test` để chỉ chạy kiểm thử HTTP mà không mở trang web.

## Thử trên trình duyệt

1. Bỏ chọn **Gửi JWT**, tạo đơn và quan sát 401. Chọn lại ô đó rồi bấm **Tạo đơn mới** để nhận 201.
2. Đổi số lượng và bấm **Cập nhật**. Chọn **Thanh toán**. Đơn đổi từ NEW sang PAID. Nút hủy biến mất và nút giao hàng xuất hiện.
3. Bấm **Giao hàng**. Trạng thái thành SHIPPED. Tạo một đơn khác để thử **Hủy đơn** rồi **Xóa**.
4. Có thể tải YAML từ góc trên bên phải. Chọn **Tắt máy chủ** để kết thúc.

## Hợp đồng HTTP

Đường dẫn gốc là `/api/v1/orders`. Mỗi đơn gồm mã, tên sản phẩm, số lượng, trạng thái và các liên kết `_links`. Khi tạo hoặc cập nhật, gửi JSON như sau.

```json
{"product": "Sổ tay", "quantity": 2}
```

| Phương thức và đường dẫn tương đối | Thao tác | Thành công |
|---|---|---|
| GET tại đường dẫn gốc | Liệt kê | 200 |
| POST tại đường dẫn gốc | Tạo đơn, trả Location | 201 |
| GET /{oid} | Xem chi tiết | 200 |
| PUT /{oid} | Thay tên sản phẩm và số lượng của đơn NEW | 200 |
| DELETE /{oid} | Xóa đơn NEW hoặc CANCELLED | 204 |
| POST /{oid}/pay | NEW → PAID | 200 |
| POST /{oid}/cancel | NEW → CANCELLED | 200 |
| POST /{oid}/ship | PAID → SHIPPED | 200 |

Mỗi liên kết gồm `href` và `method`. Giao diện lấy các nút chuyển trạng thái từ phản hồi của máy chủ. Trường `self` luôn có. Đơn NEW có thêm `pay` và `cancel`. Đơn PAID chỉ có thêm `ship`.

## Xác thực và kiểm thử

Ứng dụng tạo khóa ký mới khi chạy. Trang mẫu cấp JWT thử nghiệm có hạn một giờ cho trình duyệt trên máy này. API kiểm tra `Authorization: Bearer <JWT>`, thuật toán HS256, chữ ký, chủ thể và thời hạn. Không lưu JWT vào nhật ký. Đây là môi trường thực hành nội bộ, không có hệ thống tài khoản thật hay lưu đơn xuống đĩa.

Có 17 yêu cầu HTTP tự động. Trong đó có kiểm tra thiếu, sai và hết hạn JWT (401), số lượng không hợp lệ (400), giao hàng khi chưa trả tiền hoặc xóa đơn đã trả tiền (409), đọc lại sau khi xóa (404). Sau khi kiểm tra, dữ liệu thử được xóa khỏi bộ nhớ trước khi mở trang. Hai đơn tự động là 101 và 102 nên đơn tương tác đầu tiên là 103.

## Thư viện

`thu-vien.zip` chứa các mô-đun Python thuần của Flask, PyJWT và phụ thuộc, kèm giấy phép trong các thư mục dist-info. Nếu không dùng gói ngoại tuyến, chuyển tệp đó ra ngoài rồi chạy `python -m pip install -r requirements.txt`. Tệp YAML được kiểm tra bằng openapi-spec-validator.

## Minh chứng

Ảnh chụp đầu ra trực tiếp của `Chay.cmd --test` trong cửa sổ kiểm thử. Nội dung của lần chạy này được lưu trong `ket-qua.txt`.

![Kết quả kiểm thử](images/ket-qua.png)

![Tạo đơn trong trình duyệt](images/tao-don.png)

![Đơn đã thanh toán, có liên kết giao hàng](images/thanh-toan.png)
