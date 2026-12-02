# parabank_automation

![Playwright Automated Tests CI/CD](https://github.com/tmduyen1884/parabank_automation/actions/workflows/playwright.yml/badge.svg)

Framework automation test cho ứng dụng ngân hàng demo [ParaBank](https://parabank.parasoft.com/parabank/index.htm), viết bằng **Playwright** và **Pytest** (Python). Dự án kiểm thử các luồng nghiệp vụ ngân hàng (đăng ký, đăng nhập, mở tài khoản, chuyển tiền, thanh toán hóa đơn, vay vốn) ở cả tầng **UI** và **REST API**, kèm **đối soát dữ liệu UI - API**, **kiểm thử theo mức rủi ro** (risk-based testing), **CI/CD** trên GitHub Actions và báo cáo **Allure**.

## Điểm nổi bật

- **Kiểm thử theo rủi ro:** mỗi test gắn nhãn `critical` / `high` / `medium` theo [ma trận rủi ro](docs/risk_matrix.md) (tác động x khả năng lỗi). CI chạy nhóm `critical` và `high` trước để báo lỗi nặng sớm.
- **Đối soát UI - API:** số dư trên giao diện được so với dữ liệu từ REST API; giao dịch tạo qua UI được kiểm tra lại qua API.
- **Phát hiện lỗi nghiệp vụ thật:** ParaBank cho chuyển số tiền lớn hơn số dư (số dư thành âm). Lỗi này được theo dõi bằng test `xfail` (nhãn `known_defect`), chi tiết trong [ma trận rủi ro](docs/risk_matrix.md).
- **Page Object Model**, data-driven test (JSON + `parametrize`), tái sử dụng session (storage state), mock network, device emulation.

## Tech Stack

- Python 3.11+, Pytest, Playwright (sync API), `pytest-playwright`
- `allure-pytest` (báo cáo)
- GitHub Actions (CI/CD)

Dependency được pin version trong `requirements.txt`.

## Phạm vi kiểm thử

Tổng cộng **43 test case** (42 pass, 1 xfail do lỗi nghiệp vụ phát hiện trên hệ thống). Phân bổ theo mức rủi ro: 15 `critical`, 23 `high`, 5 `medium`.

| File | Phạm vi |
|---|---|
| `tests/test_register_login.py` | Đăng ký thành công; 9 case thiếu trường bắt buộc, trùng username, sai xác nhận mật khẩu; đăng nhập/đăng xuất; 3 case đăng nhập sai (data-driven); đăng nhập trên iPhone 14 Pro Max ở dark mode |
| `tests/test_accounts.py` | Mở tài khoản tiết kiệm; tổng số dư bằng tổng các tài khoản; chi tiết tài khoản khớp trang Overview |
| `tests/test_money_flows.py` | Chuyển tiền (3 mức tiền, kiểm tra số dư hai tài khoản); chuyển vượt số dư (`xfail`); thanh toán hóa đơn và kiểm tra bắt buộc nhập; vay vốn (được duyệt / bị từ chối); tra cứu giao dịch theo số tiền |
| `tests/test_api.py` | REST API: login hợp lệ và không hợp lệ, danh sách tài khoản, tài khoản không tồn tại, chuyển tiền, nạp tiền, lịch sử giao dịch, xin vay (2 trường hợp) |
| `tests/test_ui_api_consistency.py` | Số dư trên UI khớp API; giao dịch chuyển tiền từ UI xuất hiện đúng trong API |
| `tests/test_resilience.py` | Chặn request ảnh, mock response API tài khoản và kiểm tra UI hiển thị đúng dữ liệu mock, tái sử dụng session đã lưu |

## Cấu trúc dự án

```
.
├── .github/workflows/playwright.yml   # Pipeline CI/CD
├── Jenkinsfile                        # Pipeline Jenkins (chưa chạy trên server thật)
├── typescript/                        # Bộ test Playwright + TypeScript
├── robot/                             # Bộ test Robot Framework
├── requirements-robot.txt
├── api/parabank_api.py                # Client REST (Playwright APIRequestContext), tự thử lại khi gặp HTTP 429
├── conftest.py                        # Fixture: test data, user đã đăng ký, session, API client, mobile
├── data/test_data.json                # Test data (negative case, số tiền, case vay, thông tin người nhận)
├── docs/risk_matrix.md                # Ma trận rủi ro và lỗi phát hiện
├── pages/                             # Page Object (BasePage + từng trang)
├── tests/
├── pytest.ini                         # base_url và marker rủi ro
└── requirements.txt
```

## Bộ test bổ sung: TypeScript và Robot Framework

Cùng kịch bản nghiệp vụ (đăng nhập, API, đối soát UI - API) được viết thêm bằng hai công cụ khác để so sánh cách tiếp cận:

| Thư mục | Công cụ | Số test | Chạy |
|---|---|---|---|
| `typescript/` | Playwright Test + TypeScript | 7 | `cd typescript && npm ci && npx playwright test` |
| `robot/` | Robot Framework + Browser library (Playwright) + RequestsLibrary | 6 | `pip install -r requirements-robot.txt && rfbrowser init chromium && robot --outputdir robot/results robot/tests` |

Cả hai bộ test đã chạy pass trên máy local (Windows).

## Jenkins

`Jenkinsfile` (Declarative Pipeline) chạy lần lượt: cài môi trường, test Python (`critical` + `high`, sau đó `medium`), test TypeScript, test Robot Framework; xuất báo cáo JUnit và lưu artifact (Allure, Robot, Playwright report). Hỗ trợ agent Windows và Linux.

> Đã chạy thành công (toàn bộ giai đoạn đều thành công, các bộ test đều pass) trên Jenkins 2.580.3 cài ở máy cá nhân (Windows), dùng chế độ *Pipeline script from SCM* trỏ vào repo local. Bộ test chạy tuần tự vì ParaBank công khai giới hạn số request.

## Quyết định thiết kế

- **Một user đăng ký một lần cho cả phiên chạy.** Fixture `registered_user` (scope `session`) đăng ký qua UI, lưu storage state; các test UI dùng lại session này nên không phải đăng nhập lại.
- **Chuẩn bị dữ liệu bằng API, kiểm tra bằng UI.** Tài khoản tiết kiệm dùng chung được tạo qua API cho nhanh; test UI chỉ assert theo mức thay đổi số dư (delta), không phụ thuộc số dư tuyệt đối.
- **Locator ổn định.** Ưu tiên `id`, `name` và role; các `id` có dấu chấm (ví dụ `customer.firstName`) dùng attribute selector.
- **Xử lý giới hạn request.** ParaBank công khai nằm sau Cloudflare và trả HTTP 429 khi gọi quá nhiều. Client API tự chờ rồi thử lại; test dùng chung dữ liệu theo phiên để giảm số request.

## Cài đặt

```bash
git clone https://github.com/tmduyen1884/parabank_automation.git
cd parabank_automation

python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

## Chạy test

```bash
# Toàn bộ test
pytest tests/ -v

# Chỉ nhóm rủi ro cao
pytest tests/ -v -m "critical or high"

# Chạy ở chế độ headed (xem trình duyệt)
pytest tests/test_register_login.py --headed

# Cùng option với CI, kèm kết quả Allure
pytest tests/ -v --tracing=retain-on-failure --screenshot=only-on-failure --alluredir=allure-results
```

Mặc định test gọi tới ParaBank công khai nên cần Internet. Nếu gặp HTTP 429, chờ vài phút rồi chạy lại.

Để chạy nhanh và không bị giới hạn request, tự chạy ParaBank bằng Docker rồi trỏ test sang đó (biến `PARABANK_URL` được cả Python, TypeScript và Robot đọc):

```bash
docker run -d --name parabank -p 8080:8080 parasoft/parabank
# PowerShell: $env:PARABANK_URL = "http://localhost:8080/parabank/"
export PARABANK_URL=http://localhost:8080/parabank/
pytest tests/ -v
```

## Allure Report

Cần cài [Allure command-line](https://allurereport.org/docs/install/) (không nằm trong `requirements.txt`).

```bash
pytest tests/ --alluredir=allure-results
allure serve allure-results
```

## CI/CD (GitHub Actions)

Workflow: `.github/workflows/playwright.yml`

- **Trigger:** push và pull request vào `main` / `master`, hoặc chạy tay (`workflow_dispatch`)
- **Runner:** `ubuntu-latest`, Python 3.11, bật cache pip
- **Môi trường kiểm thử:** job tự chạy ParaBank bằng Docker (`parasoft/parabank`, cổng 8080) và đặt `PARABANK_URL=http://localhost:8080/parabank/`, nên không phụ thuộc ParaBank công khai (bị Cloudflare chặn IP máy chủ CI)
- **Các bước:** chạy ParaBank, cài dependency, cài Chromium, chạy nhóm `critical` + `high`, nhóm `medium`, sau đó bộ TypeScript và Robot Framework
- **Artifact (14 ngày):** `allure-results` luôn được upload; trace và screenshot chỉ upload khi có test lỗi

Workflow chỉ upload `allure-results` thô, chưa build hay publish báo cáo HTML.
