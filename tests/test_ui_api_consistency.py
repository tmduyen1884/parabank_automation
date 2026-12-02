"""Đối soát dữ liệu giữa giao diện và API (tương tự đối soát UI với CSDL trong kiểm thử dữ liệu)."""
import allure
import pytest
from playwright.sync_api import Page

from pages.accounts_page import OverviewPage
from pages.money_pages import TransferPage


@allure.feature("Đối soát UI - API")
class TestUiApiConsistency:
    @pytest.mark.critical
    def test_overview_balances_match_api(self, user_page: Page, api, registered_user, accounts):
        overview = OverviewPage(user_page)
        overview.open()
        api_accounts = api.get_accounts(registered_user["customer_id"]).json()
        assert sorted(overview.account_ids()) == sorted(str(a["id"]) for a in api_accounts)
        for account in api_accounts:
            assert overview.balance(str(account["id"])) == pytest.approx(account["balance"])

    @pytest.mark.critical
    def test_ui_transfer_is_reflected_in_api(self, user_page: Page, api, accounts):
        checking, savings = accounts
        before = api.get_account(int(savings)).json()["balance"]

        transfer = TransferPage(user_page)
        transfer.open()
        transfer.transfer(checking, savings, 30)
        assert "Transfer Complete!" in transfer.get_result()

        assert api.get_account(int(savings)).json()["balance"] == pytest.approx(before + 30)
        descriptions = [t["description"] for t in api.get_transactions(int(savings)).json()]
        assert "Funds Transfer Received" in descriptions
