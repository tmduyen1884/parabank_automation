"""Mock network và tái sử dụng session."""
import json

import allure
import pytest
from playwright.sync_api import Page, expect

from pages.accounts_page import OverviewPage


@allure.feature("Mock network & session")
class TestResilience:
    @pytest.mark.medium
    def test_overview_renders_without_images(self, user_page: Page):
        """Chặn toàn bộ request ảnh; trang Overview vẫn hiển thị đủ dữ liệu tài khoản."""
        user_page.route("**/*.{png,jpg,jpeg,gif}", lambda route: route.abort())
        overview = OverviewPage(user_page)
        overview.open()
        assert len(overview.account_ids()) >= 1

    @pytest.mark.medium
    def test_overview_shows_mocked_account_data(self, user_page: Page):
        """Mock response API tài khoản: giao diện phải hiển thị đúng số dư do mock trả về."""
        fake = [{"id": 11111, "customerId": 1, "type": "CHECKING", "balance": 12345.67}]
        user_page.route(
            "**/services_proxy/bank/customers/*/accounts",
            lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(fake)),
        )
        overview = OverviewPage(user_page)
        overview.open()
        assert overview.account_ids() == ["11111"]
        assert overview.balance("11111") == pytest.approx(12345.67)

    @pytest.mark.high
    def test_reuse_saved_session_skips_login(self, user_page: Page, registered_user):
        """Dùng storage state: vào thẳng Overview, không thấy form đăng nhập."""
        user_page.goto("overview.htm")
        expect(user_page.get_by_role("heading", name="Accounts Overview")).to_be_visible()
        expect(user_page.locator("input[value='Log In']")).to_have_count(0)
        expect(user_page.get_by_role("link", name="Log Out")).to_be_visible()
