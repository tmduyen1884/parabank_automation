"""Luồng liên quan trực tiếp đến tiền - nhóm rủi ro Cao (critical)."""
import json
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Page

from pages.accounts_page import OverviewPage
from pages.money_pages import BillPayPage, FindTransactionsPage, LoanPage, TransferPage

DATA = json.loads((Path(__file__).parent.parent / "data" / "test_data.json").read_text(encoding="utf-8"))


@allure.feature("Chuyển tiền")
class TestTransfer:
    @pytest.mark.critical
    @pytest.mark.parametrize("amount", DATA["transfer_amounts"], ids=lambda a: f"amount_{a}")
    def test_transfer_updates_both_balances(self, user_page: Page, accounts, amount):
        checking, savings = accounts
        overview = OverviewPage(user_page)
        overview.open()
        before_from, before_to = overview.balance(checking), overview.balance(savings)

        transfer = TransferPage(user_page)
        transfer.open()
        transfer.transfer(checking, savings, amount)
        result = transfer.get_result()
        assert "Transfer Complete!" in result
        assert f"${float(amount):.2f} has been transferred from account #{checking} to account #{savings}" in result

        overview.open()
        assert overview.balance(checking) == pytest.approx(before_from - amount)
        assert overview.balance(savings) == pytest.approx(before_to + amount)

    @pytest.mark.critical
    @pytest.mark.known_defect
    @pytest.mark.xfail(reason="Lỗi phát hiện trên ParaBank: cho chuyển số tiền lớn hơn số dư, số dư thành âm", strict=False)
    def test_transfer_more_than_balance_is_rejected(self, api, accounts):
        """Kỳ vọng nghiệp vụ: không được chuyển vượt số dư. Thực tế hệ thống vẫn chấp nhận."""
        checking, savings = accounts
        balance = api.get_account(int(savings)).json()["balance"]
        response = api.transfer(int(savings), int(checking), balance + 5000)
        after = api.get_account(int(savings)).json()["balance"]
        assert not response.ok or after >= 0, f"Số dư sau chuyển là {after}"


@allure.feature("Thanh toán hóa đơn")
class TestBillPay:
    @pytest.mark.critical
    def test_bill_payment_success_and_balance_decreases(self, user_page: Page, accounts, test_data):
        checking, _ = accounts
        payee = test_data["bill_payee"]
        overview = OverviewPage(user_page)
        overview.open()
        before = overview.balance(checking)

        bill = BillPayPage(user_page)
        bill.open()
        bill.pay(payee, checking)
        result = bill.get_result()
        assert "Bill Payment Complete" in result
        assert f"Bill Payment to {payee['name']} in the amount of ${payee['amount']:.2f} from account {checking} was successful" in result

        overview.open()
        assert overview.balance(checking) == pytest.approx(before - payee["amount"])

    @pytest.mark.high
    def test_bill_payment_required_fields(self, user_page: Page):
        bill = BillPayPage(user_page)
        bill.open()
        errors = bill.submit_empty()
        assert "Payee name is required." in errors
        assert "Address is required." in errors
        assert "The amount cannot be empty." in [e.strip() for e in errors]


@allure.feature("Vay vốn")
class TestLoan:
    @pytest.mark.critical
    @pytest.mark.parametrize("case", DATA["loan_cases"], ids=lambda c: c["case_name"])
    def test_loan_decision(self, user_page: Page, accounts, case):
        checking, _ = accounts
        loan = LoanPage(user_page)
        loan.open()
        status = loan.apply(case["amount"], case["down_payment"], checking)
        assert status == case["status"]
        if case["status"] == "Denied":
            assert "We cannot grant a loan in that amount" in user_page.locator("#loanRequestDenied").inner_text()
        else:
            assert "your loan has been approved" in user_page.locator("#loanRequestApproved").inner_text()


@allure.feature("Tra cứu giao dịch")
class TestFindTransactions:
    @pytest.mark.medium
    def test_find_transaction_by_amount(self, user_page: Page, api, accounts):
        checking, savings = accounts
        assert api.transfer(int(checking), int(savings), 12.34).ok  # tạo giao dịch bằng API cho nhanh

        find = FindTransactionsPage(user_page)
        find.open()
        descriptions = find.by_amount(checking, "12.34")
        assert "Funds Transfer Sent" in descriptions
