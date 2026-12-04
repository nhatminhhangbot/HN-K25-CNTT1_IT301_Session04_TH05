"""Nghiệp vụ lịch sử giao dịch ví ZaloPay của một người dùng.

Mỗi giao dịch là một list: [mã giao dịch, loại "NAP" hoặc "CHI", số tiền (đồng)]. Lịch sử xếp theo thời gian.
Số dư = tổng NAP - tổng CHI. Có hai cách cài: ĐỆ QUY (theo chỉ số, không cắt list) và VÒNG LẶP.
"""
import timeit

RECURSION_SAFE = 500           # lịch sử dài hơn mức này thì không dùng bản đệ quy
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. 411000 -> "411.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Số dư của txs[i:]. Đệ quy theo chỉ số i (không cắt list), không vòng lặp."""
    if i >= len(txs):
        return 0
    tx = txs[i]
    signed_amount = tx[2] if tx[1] == "NAP" else -tx[2]
    return signed_amount + net_rec(txs, i + 1)


def net_loop(txs):
    """Số dư, viết bằng vòng lặp."""
    total_balance = 0
    for tx in txs:
        if tx[1] == "NAP":
            total_balance += tx[2]
        else:
            total_balance -= tx[2]
    return total_balance


def balance(txs):
    """Trả về bộ (số dư, "đệ quy" hoặc "vòng lặp"): dùng net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    if len(txs) <= RECURSION_SAFE:
        return (net_rec(txs), "đệ quy")
    return (net_loop(txs), "vòng lặp")


def largest_spend(txs, i=0):
    """Khoản CHI lớn nhất trong txs[i:] (giao dịch, list) hoặc None; bằng nhau lấy khoản đứng trước.
    Đệ quy theo chỉ số, không vòng lặp, không max()."""
    if i >= len(txs):
        return None
    best_after = largest_spend(txs, i + 1)
    current_tx = txs[i]
    if current_tx[1] != "CHI":
        return best_after
    # Dùng >= để khi số tiền bằng nhau thì ưu tiên giao dịch đứng trước (current_tx).
    if best_after is None or current_tx[2] >= best_after[2]:
        return current_tx
    return best_after


def add_tx(txs, kind_text, amount_text):
    """Ghi giao dịch vào cuối lịch sử, mã "ZP" + số thứ tự 3 chữ số; trả về giao dịch. Lỗi (lịch sử giữ nguyên):
    "Loại phải là NAP hoặc CHI", "Số tiền phải là số nguyên dương", "Số dư không đủ: còn <tiền>"."""
    tx_kind = kind_text.strip().upper()
    if tx_kind not in ("NAP", "CHI"):
        raise ValueError("Loại phải là NAP hoặc CHI")

    cleaned_amount = amount_text.strip()
    if not cleaned_amount.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương")
    amount_value = int(cleaned_amount)
    if amount_value <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    available_balance = net_loop(txs)
    if tx_kind == "CHI" and amount_value > available_balance:
        raise ValueError(f"Số dư không đủ: còn {money(available_balance)}")

    next_code = f"ZP{len(txs) + 1:03d}"
    created_tx = [next_code, tx_kind, amount_value]
    txs.append(created_tx)
    return created_tx


def benchmark(sizes, number=20):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần net_rec và net_loop (ms).
    Trả về list bộ (n, ms đệ quy, ms vòng lặp)."""
    benchmark_rows = []
    for size in sizes:
        sample_txs = make_big_txs(size)
        rec_ms = timeit.timeit(lambda: net_rec(
            sample_txs), number=number) / number * 1000
        loop_ms = timeit.timeit(lambda: net_loop(
            sample_txs), number=number) / number * 1000
        benchmark_rows.append((size, rec_ms, loop_ms))
    return benchmark_rows


def recursion_fails(n):
    """True nếu net_rec trên make_big_txs(n) gặp RecursionError, False nếu chạy được."""
    sample_txs = make_big_txs(n)
    try:
        net_rec(sample_txs)
        return False
    except RecursionError:
        return True
