# Ma trận rủi ro (Risk Matrix)

Tài liệu này giải thích vì sao các test trong dự án được gắn nhãn `critical`, `high`, `medium`.
Mức rủi ro = **Tác động** (nếu lỗi xảy ra trong ngân hàng thật) x **Khả năng xảy ra lỗi** (độ phức tạp, số lần thay đổi, nhiều thành phần phối hợp).

Thang điểm: Thấp = 1, Trung bình = 2, Cao = 3. Mức rủi ro = Tác động x Khả năng.
Điểm 6-9 là `critical`, 4-5 là `high`, 1-3 là `medium`.

| Chức năng | Tác động | Khả năng lỗi | Điểm | Nhãn | Lý do |
|---|---|---|---|---|---|
| Chuyển tiền (Transfer) | 3 | 3 | 9 | `critical` | Sai số dư hoặc cho chuyển vượt số dư gây mất tiền trực tiếp; nhiều thành phần (UI, API, 2 tài khoản) |
| Thanh toán hóa đơn (Bill Pay) | 3 | 2 | 6 | `critical` | Trừ tiền khách hàng; nhiều trường dữ liệu đầu vào |
| Vay vốn (Request Loan) | 3 | 2 | 6 | `critical` | Quyết định duyệt/từ chối ảnh hưởng tài chính; có quy tắc nghiệp vụ |
| Đối soát số dư UI - API | 3 | 2 | 6 | `critical` | Số hiển thị cho khách phải khớp dữ liệu thật |
| Mở tài khoản | 3 | 1 | 3 | `critical` (giữ cao) | Tác động lớn, và là bước chuẩn bị của mọi luồng tiền phía sau |
| Đăng nhập, đăng xuất | 3 | 1 | 3 | `critical` (giữ cao) | Cổng vào hệ thống; lỗi ảnh hưởng bảo mật |
| Đăng ký, kiểm tra dữ liệu bắt buộc | 2 | 2 | 4 | `high` | Dữ liệu khách hàng sai làm hỏng các luồng sau |
| Đăng nhập sai (negative) | 2 | 2 | 4 | `high` | Thông báo và hành vi khi sai thông tin phải đúng, tránh lộ thông tin |
| REST API: login, tài khoản, giao dịch | 2 | 2 | 4 | `high` | Là nguồn dữ liệu cho UI và hệ thống khác |
| Tra cứu giao dịch | 1 | 2 | 2 | `medium` | Chỉ đọc, không đổi số dư |
| Giao diện mobile, dark mode | 1 | 2 | 2 | `medium` | Ảnh hưởng trải nghiệm, ít ảnh hưởng dữ liệu |
| Mock network (chặn ảnh, mock API) | 1 | 2 | 2 | `medium` | Kiểm tra khả năng chịu lỗi của giao diện |

Hai nhóm `critical` và `high` được chạy trước trong CI (`pytest -m "critical or high"`), nên lỗi nặng được báo sớm.

## Lỗi phát hiện khi chạy test, được theo dõi bằng test xfail

| Mã | Mô tả | Test |
|---|---|---|
| KD-01 | Hệ thống cho chuyển số tiền lớn hơn số dư, số dư tài khoản nguồn trở thành số âm (kỳ vọng nghiệp vụ: từ chối giao dịch) | `test_transfer_more_than_balance_is_rejected` (`xfail`, nhãn `known_defect`) |

Test được đánh dấu `xfail` (không `strict`): hiện tại báo "xfailed". Khi hệ thống sửa lỗi, test sẽ chuyển thành "xpassed", báo hiệu cần bỏ đánh dấu `xfail`.
