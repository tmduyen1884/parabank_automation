import json
import os
import time
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Playwright

from api.parabank_api import ParaBankAPI
from pages.login_page import LoginPage
from pages.register_page import RegisterPage

PROJECT_ROOT = Path(__file__).parent.resolve()
# Mặc định chạy với ParaBank công khai; đặt PARABANK_URL để trỏ sang bản tự chạy (vd. Docker trong CI)
BASE_URL = os.environ.get("PARABANK_URL", "https://parabank.parasoft.com/parabank/").rstrip("/") + "/"


@pytest.fixture(scope="session")
def base_url():
    """Ghi đè base_url của pytest-playwright để fixture `page` mặc định cũng theo PARABANK_URL."""
    return BASE_URL


@pytest.fixture(scope="session")
def test_data():
    """Tải dữ liệu kiểm thử từ data/test_data.json."""
    with open(PROJECT_ROOT / "data" / "test_data.json", "r", encoding="utf-8") as file:
        return json.load(file)


def unique_username(prefix: str = "qa") -> str:
    """Username không trùng giữa các lần chạy (ParaBank là môi trường demo dùng chung)."""
    return f"{prefix}{int(time.time())}{uuid.uuid4().hex[:5]}"


# -------------------------------------------------------------
# NGƯỜI DÙNG TEST: đăng ký 1 lần/phiên chạy qua UI, các test sau dùng lại session
# -------------------------------------------------------------
@pytest.fixture(scope="session")
def registered_user(browser: Browser, playwright: Playwright, test_data, tmp_path_factory):
    username, password = unique_username(), test_data["password"]

    context = browser.new_context(base_url=BASE_URL)
    page = context.new_page()
    register = RegisterPage(page)
    register.register(test_data["customer"], username, password)
    assert "Welcome" in register.get_heading(), "Đăng ký không thành công"

    state_path = tmp_path_factory.mktemp("auth") / "state.json"
    context.storage_state(path=str(state_path))
    context.close()

    request = playwright.request.new_context(base_url=BASE_URL, extra_http_headers={"Accept": "application/json"})
    customer = ParaBankAPI(request).login(username, password).json()
    request.dispose()

    return {"username": username, "password": password, "customer_id": customer["id"], "state": str(state_path)}


# -------------------------------------------------------------
# UI: context đã đăng nhập (tái sử dụng storage state), và context mobile
# -------------------------------------------------------------
@pytest.fixture
def user_context(browser: Browser, registered_user):
    context = browser.new_context(base_url=BASE_URL, storage_state=registered_user["state"])
    yield context
    context.close()


@pytest.fixture
def user_page(user_context):
    page = user_context.new_page()
    yield page
    page.close()


@pytest.fixture
def mobile_page(browser: Browser, playwright: Playwright):
    """Giả lập iPhone 14 Pro Max, dark mode, chưa đăng nhập."""
    config = playwright.devices["iPhone 14 Pro Max"]
    context = browser.new_context(**config, color_scheme="dark", base_url=BASE_URL)
    page = context.new_page()
    yield page
    context.close()


@pytest.fixture
def login_page(page):
    return LoginPage(page)


# -------------------------------------------------------------
# API: client dùng cho assert dữ liệu và chuẩn bị dữ liệu nhanh
# -------------------------------------------------------------
@pytest.fixture(scope="session")
def api(playwright: Playwright):
    request = playwright.request.new_context(base_url=BASE_URL, extra_http_headers={"Accept": "application/json"})
    yield ParaBankAPI(request)
    request.dispose()


@pytest.fixture(scope="session")
def accounts(api, registered_user):
    """Trả về (checking_id, savings_id) của user test; savings mở mới 1 lần/phiên bằng API.

    ParaBank công khai nằm sau Cloudflare và giới hạn số request (HTTP 429), nên dùng chung
    cặp tài khoản này; các test chỉ assert theo mức thay đổi số dư (delta), không theo số tuyệt đối.
    """
    cid = registered_user["customer_id"]
    existing = api.get_accounts(cid).json()
    checking = next(a["id"] for a in existing if a["type"] == "CHECKING")
    created = api.create_account(cid, 1, checking)
    assert created.ok, created.text()
    return str(checking), str(created.json()["id"])
