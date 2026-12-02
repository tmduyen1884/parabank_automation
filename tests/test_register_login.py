import json
import re
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Page, expect

from conftest import unique_username
from pages.login_page import LoginPage
from pages.register_page import RegisterPage

DATA = json.loads((Path(__file__).parent.parent / "data" / "test_data.json").read_text(encoding="utf-8"))


@allure.feature("Đăng ký")
class TestRegister:
    @pytest.mark.high
    def test_register_success(self, page: Page, test_data):
        username = unique_username()
        register = RegisterPage(page)
        register.register(test_data["customer"], username, test_data["password"])
        assert register.get_heading() == f"Welcome {username}"
        expect(page.locator("#rightPanel")).to_contain_text("Your account was created successfully")

    @pytest.mark.high
    @pytest.mark.parametrize("case", DATA["register_required_fields"], ids=lambda c: c["case_name"])
    def test_register_missing_required_field(self, page: Page, test_data, case):
        register = RegisterPage(page)
        register.open()
        register.fill_form(test_data["customer"], unique_username(), test_data["password"], skip=case["field"])
        register.submit()
        assert register.field_error(case["field"]) == case["error"]

    @pytest.mark.high
    def test_register_duplicate_username(self, page: Page, test_data, registered_user):
        register = RegisterPage(page)
        register.open()
        register.fill_form(test_data["customer"], registered_user["username"], test_data["password"])
        register.submit()
        assert register.field_error("customer.username") == "This username already exists."

    @pytest.mark.high
    def test_register_password_mismatch(self, page: Page, test_data):
        register = RegisterPage(page)
        register.open()
        register.fill_form(test_data["customer"], unique_username(), test_data["password"], confirm="Khac@123")
        register.submit()
        assert register.field_error("repeatedPassword") == "Passwords did not match."


@allure.feature("Đăng nhập")
class TestLogin:
    @pytest.mark.critical
    def test_login_success_then_logout(self, page: Page, registered_user):
        login = LoginPage(page)
        login.open()
        login.login(registered_user["username"], registered_user["password"])
        expect(page).to_have_url(re.compile(r"/overview\.htm"))
        expect(page.get_by_role("heading", name="Accounts Overview")).to_be_visible()
        login.logout()
        expect(page.locator(LoginPage.LOGIN_BTN)).to_be_visible()

    @pytest.mark.high
    @pytest.mark.parametrize("case", DATA["invalid_login"], ids=lambda c: c["case_name"])
    def test_login_invalid_credentials(self, page: Page, registered_user, case):
        username = registered_user["username"] if case["username"] == "{existing}" else case["username"]
        login = LoginPage(page)
        login.open()
        login.login(username, case["password"])
        assert case["error"] in login.get_error()
        expect(page).not_to_have_url(re.compile(r"/overview\.htm"))

    @pytest.mark.medium
    def test_login_on_mobile_dark_mode(self, mobile_page: Page, registered_user):
        """Giao diện đăng nhập vẫn dùng được trên iPhone 14 Pro Max + dark mode."""
        login = LoginPage(mobile_page)
        login.open()
        assert mobile_page.evaluate("window.matchMedia('(prefers-color-scheme: dark)').matches")
        login.login(registered_user["username"], registered_user["password"])
        expect(mobile_page).to_have_url(re.compile(r"/overview\.htm"))
