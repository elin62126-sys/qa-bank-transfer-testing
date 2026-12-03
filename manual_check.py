"""
手動測試小工具：模擬「網銀轉帳畫面」，讓你一筆一筆輸入、親手驗證。

執行：python manual_check.py
真實工作中，這一步通常是在測試環境的網頁或 App 上點來點去。
"""
from app.transfer import Account, TransferError, transfer


def ask(prompt, default):
    raw = input(f"{prompt}（直接按 Enter = {default}）：").strip()
    return raw or str(default)


def parse_amount(raw):
    """盡量照使用者輸入的原樣送進系統，讓你能測 0、負數、小數、文字。"""
    try:
        return int(raw)
    except ValueError:
        try:
            return float(raw)
        except ValueError:
            return raw


def main():
    print("=" * 44)
    print("  迷你網銀轉帳（測試環境）  輸入 q 離開")
    print("=" * 44)
    while True:
        balance = ask("\n轉出帳戶餘額", 10000)
        if balance.lower() == "q":
            break
        kind = ask("自行轉帳輸入 1、跨行輸入 2、轉給自己輸入 3", 1)
        today = ask("今日已轉出金額", 0)
        amount_raw = ask("轉帳金額", 1000)

        src = Account("A001", "100", int(balance), transferred_today=int(today))
        if kind == "3":
            dst = src
        else:
            dst = Account("B002", "100" if kind == "1" else "200", 0)

        before = src.balance
        try:
            result = transfer(src, dst, parse_amount(amount_raw))
            print(f"  ✅ 成功：轉帳 {result['amount']} 元，手續費 {result['fee']} 元，"
                  f"轉出餘額 {before} → {result['src_balance']}")
        except TransferError as e:
            print(f"  ❌ 失敗：{e.code} {e.message}（轉出餘額 {before} → {src.balance}）")
        print("  👉 跟「預期結果」比一比，一樣嗎？")


if __name__ == "__main__":
    main()
