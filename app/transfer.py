"""
迷你網銀「轉帳功能」—— 這就是我們要測試的系統（SUT, System Under Test）

在真實工作中，這份程式是 RD（開發工程師）寫的，QA 通常「不需要看懂每一行」，
而是根據「需求規格」去驗證它的行為對不對。
這份程式裡藏了 bug，請用測試把它找出來，不要靠讀程式碼找。
"""
from dataclasses import dataclass

SINGLE_LIMIT = 50_000   # 單筆上限
DAILY_LIMIT = 100_000   # 每日累計上限
INTERBANK_FEE = 15      # 跨行手續費


class TransferError(Exception):
    """轉帳失敗時拋出，帶有錯誤代碼 code，例如 E001。"""

    def __init__(self, code: str, message: str):
        super().__init__(f"{code} {message}")
        self.code = code
        self.message = message


@dataclass
class Account:
    account_no: str            # 帳號
    bank_code: str             # 銀行代碼
    balance: int               # 餘額
    transferred_today: int = 0  # 今日已轉出金額


def transfer(src: Account, dst: Account, amount) -> dict:
    """從 src 轉 amount 元到 dst。成功回傳結果字典，失敗拋出 TransferError。"""
    if src.account_no == dst.account_no and src.bank_code == dst.bank_code:
        raise TransferError("E005", "不可轉帳給自己")

    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 1:
        raise TransferError("E001", "轉帳金額需為 1 元以上的整數")

    if amount > SINGLE_LIMIT:
        raise TransferError("E002", "超過單筆轉帳上限 50,000 元")

    if src.transferred_today + amount > DAILY_LIMIT:
        raise TransferError("E004", "超過每日累計轉帳上限 100,000 元")

    fee = 0 if src.bank_code == dst.bank_code else INTERBANK_FEE

    if src.balance < amount + fee:
        raise TransferError("E003", "餘額不足")

    src.balance -= amount + fee
    dst.balance += amount
    src.transferred_today += amount
    return {
        "status": "SUCCESS",
        "amount": amount,
        "fee": fee,
        "src_balance": src.balance,
    }
