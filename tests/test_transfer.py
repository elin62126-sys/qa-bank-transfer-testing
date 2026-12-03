"""
自動化測試：把 docs/03_test_cases.csv 裡的每一列，變成程式可以自動執行的檢查。

執行：python -m pytest -v
每個測試的 id（例如 TC-08）都對應到測試案例表的「案例編號」，
這叫做「可追溯性（traceability）」：報告上一看就知道哪條需求沒過。
"""
import pytest

from app.transfer import Account, TransferError, transfer

OWN_BANK, OTHER_BANK = "100", "200"


def make_accounts(balance, interbank=False, transferred_today=0):
    """前置條件：準備好轉出、轉入兩個帳戶（測試資料）。"""
    src = Account("A001", OWN_BANK, balance, transferred_today)
    dst = Account("B002", OTHER_BANK if interbank else OWN_BANK, 0)
    return src, dst


# ---------- 成功的案例：檢查手續費和餘額 ----------
# (案例編號, 轉出餘額, 是否跨行, 今日已轉, 金額, 預期手續費, 預期轉出餘額)
SUCCESS_CASES = [
    ("TC-01", 10_000, False, 0, 1_000, 0, 9_000),
    ("TC-02", 10_000, True, 0, 1_000, 15, 8_985),
    ("TC-03", 10_000, False, 0, 1, 0, 9_999),
    ("TC-08", 100_000, False, 0, 50_000, 0, 50_000),
    ("TC-10", 5_000, False, 0, 5_000, 0, 0),
    ("TC-13", 100_000, False, 60_000, 40_000, 0, 60_000),
]


@pytest.mark.parametrize(
    "balance, interbank, today, amount, exp_fee, exp_balance",
    [c[1:] for c in SUCCESS_CASES],
    ids=[c[0] for c in SUCCESS_CASES],
)
def test_transfer_success(balance, interbank, today, amount, exp_fee, exp_balance):
    src, dst = make_accounts(balance, interbank, today)

    result = transfer(src, dst, amount)                 # 執行

    assert result["status"] == "SUCCESS"                # 驗證
    assert result["fee"] == exp_fee
    assert src.balance == exp_balance
    assert dst.balance == amount


# ---------- 失敗的案例：檢查錯誤代碼，而且餘額不能變 ----------
# (案例編號, 轉出餘額, 是否跨行, 今日已轉, 金額, 預期錯誤代碼)
ERROR_CASES = [
    ("TC-04", 10_000, False, 0, 0, "E001"),
    ("TC-05", 10_000, False, 0, -100, "E001"),
    ("TC-06", 10_000, False, 0, 100.5, "E001"),
    ("TC-07", 10_000, False, 0, "1000", "E001"),
    ("TC-09", 100_000, False, 0, 50_001, "E002"),
    ("TC-11", 5_000, False, 0, 5_001, "E003"),
    ("TC-12", 5_000, True, 0, 5_000, "E003"),
    ("TC-14", 100_000, False, 60_000, 40_001, "E004"),
]


@pytest.mark.parametrize(
    "balance, interbank, today, amount, exp_code",
    [c[1:] for c in ERROR_CASES],
    ids=[c[0] for c in ERROR_CASES],
)
def test_transfer_rejected(balance, interbank, today, amount, exp_code):
    src, dst = make_accounts(balance, interbank, today)

    with pytest.raises(TransferError) as err:
        transfer(src, dst, amount)

    assert err.value.code == exp_code
    assert src.balance == balance, "失敗時轉出餘額不應變動"
    assert dst.balance == 0, "失敗時轉入餘額不應變動"


def test_tc15_cannot_transfer_to_self():
    src, _ = make_accounts(10_000)
    with pytest.raises(TransferError) as err:
        transfer(src, src, 1_000)
    assert err.value.code == "E005"
    assert src.balance == 10_000
