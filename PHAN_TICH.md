# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng                          | Dữ liệu nhập (kiểu)                                                                                                                                             | Kết quả in ra khi hợp lệ                                                                                                                                                                      | Thông báo trong các bẫy                                                                                                                                                                                                                 |
| ---------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Xem số dư và khoản chi lớn nhất | Không nhập từ bàn phím (đọc danh sách `txs` hiện tại)                                                                                                           | In `Số dư: <tiền> (tính bằng <đệ quy hoặc vòng lặp>, <n> giao dịch)`. Nếu `len(txs) <= 500`, in thêm `Khoản chi lớn nhất: <mã> <tiền>` (hoặc `Không có khoản chi.` nếu chưa có giao dịch CHI) | Lịch sử dài (> 500 giao dịch, ví dụ 20.006 hoặc 100.000): tự động dùng `vòng lặp` để tránh lỗi tràn ngăn xếp; không gọi hàm đệ quy tìm khoản chi lớn nhất                                                                               |
| 2. Nạp hoặc chi                    | 1) Loại giao dịch: `"NAP"` hoặc `"CHI"` (`str`, không phân biệt hoa thường, tự cắt khoảng trắng)<br>2) Số tiền: chuỗi số nguyên dương (`str`, ví dụ `"150000"`) | Thêm giao dịch mới với mã `ZPxxx` vào cuối danh sách; in `Đã ghi <mã>. Số dư: <tiền>`                                                                                                         | - Loại khác NAP/CHI: `Lỗi: Loại phải là NAP hoặc CHI`<br>- Số tiền <= 0, số thực, chữ hoặc rỗng: `Lỗi: Số tiền phải là số nguyên dương`<br>- Chi vượt số dư hiện có: `Lỗi: Số dư không đủ: còn <tiền>` (chi đúng bằng số dư vẫn hợp lệ) |
| 3. Nạp lịch sử dài (giả lập)       | Không nhập từ bàn phím (tự sinh 20.000 giao dịch từ `make_big_txs(20000)`)                                                                                      | Nối thêm 20.000 giao dịch vào lịch sử hiện tại; in `Đã nạp lịch sử <tổng_số> giao dịch.`                                                                                                      | Đảm bảo thao tác nối list nhanh, khi quay lại Chức năng 1 chương trình chuyển sang dùng vòng lặp hoàn toàn                                                                                                                              |
| 4. Đo đệ quy và vòng lặp           | Không nhập từ bàn phím (chạy tự động trên các kích thước `200, 400, 800` và kiểm thử `5000`)                                                                    | In bảng so sánh thời gian chạy trung bình (ms) giữa đệ quy và vòng lặp; in dòng kết quả kiểm tra 5.000 giao dịch: `Đệ quy với 5000 giao dịch: gặp RecursionError`                             | Lỗi `RecursionError` ở mức 5.000 giao dịch được bắt gọn bằng khối `try...except RecursionError` nên chương trình không bị dừng đột ngột                                                                                                 |
| 5. Thoát                           | Chọn `"5"` tại menu chính                                                                                                                                       | In `Đã đăng xuất ví. Tạm biệt!` và thoát vòng lặp chính                                                                                                                                       | Không có                                                                                                                                                                                                                                |

## 2. Luồng chương trình

1. **Khởi tạo:** Gọi `txs = make_txs()` để nạp 6 giao dịch mẫu ban đầu (tổng số dư 411.000đ).
2. **Vòng lặp chính (`while True`):**
   - Gọi `show_menu()` để hiển thị 5 chức năng của ví ZaloPay.
   - Đọc chuỗi lựa chọn `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Phân nhánh xử lý:
     - **Nếu `choice == "1"`:** Gọi `summary(txs)`. Hàm gọi `balance(txs)` để lấy `(tong_tien, phuong_phap)` (tự động chọn `net_rec` nếu `len(txs) <= 500`, ngược lại chọn `net_loop`). In dòng thông báo số dư. Nếu `len(txs) <= 500`, gọi tiếp `largest_spend(txs)` để tìm và in khoản chi lớn nhất (nếu có).
     - **Nếu `choice == "2"`:** Lần lượt đọc `kind_text = input("Loại (NAP/CHI): ")` và `amount_text = input("Số tiền (đồng): ")`. Đưa vào khối `try...except ValueError as err:` gọi `add_tx(txs, kind_text, amount_text)`. Nếu hợp lệ, tính lại số dư mới và in xác nhận; nếu ném ngoại lệ `ValueError`, in `Lỗi: {err}` và giữ nguyên danh sách `txs`.
     - **Nếu `choice == "3"`:** Gọi `txs.extend(make_big_txs(20000))` và in `Đã nạp lịch sử {len(txs)} giao dịch.`.
     - **Nếu `choice == "4"`:** Gọi `benchmark_menu()` để đo thời gian thực thi của `net_rec` và `net_loop` với `n = 200, 400, 800` bằng `timeit`, in bảng kết quả, sau đó gọi `recursion_fails(5000)` để kiểm tra và in thông báo về `RecursionError`.
     - **Nếu `choice == "5"`:** In `Đã đăng xuất ví. Tạm biệt!` và thực hiện lệnh `break` để thoát chương trình.
     - **Trường hợp còn lại:** In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và lặp lại menu.

## 3. Call stack của net_rec

Hình call stack với 3 giao dịch (giả sử `txs = [["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000]]`):

```text
Gọi xuống (Push frame):
net_rec(txs, i=0)
  └── chờ +500000 + net_rec(txs, i=1)
        └── chờ -45000 + net_rec(txs, i=2)
              └── chờ -120000 + net_rec(txs, i=3)
                    └── chạm điều kiện dừng (i == 3 == len(txs)) -> trả về 0

Trả ngược lên (Pop frame & cộng dồn):
net_rec(txs, i=3) ──> 0
net_rec(txs, i=2) ──> -120000 + 0 = -120000
net_rec(txs, i=1) ──> -45000 + (-120000) = -165000
net_rec(txs, i=0) ──> 500000 + (-165000) = 335000
```

Số khung cùng lúc với n giao dịch, bộ nhớ phụ:

- Với lịch sử có `n` giao dịch, `net_rec` gọi đệ quy từ chỉ số `i = 0` đến điều kiện dừng `i = n`, nên có tối đa `n + 1` khung ngăn xếp cùng tồn tại trên call stack tại thời điểm chạm đáy đệ quy.
- Bộ nhớ phụ: `O(n)` do lưu trữ `n + 1` khung hàm trên call stack; mỗi khung chỉ giữ tham chiếu tới `txs` và biến chỉ số `i` nên chi phí trên từng khung là `O(1)`, không sao chép lại danh sách.

sys.getrecursionlimit() trên máy của bạn:

- Giá trị `sys.getrecursionlimit()` trên máy đo: `1000`.
- Vì sao 5.000 giao dịch gây `RecursionError`: để xử lý 5.000 giao dịch, `net_rec` cần mở liên tiếp `5.001` khung hàm trên call stack trước khi trả về. Độ sâu này vượt xa giới hạn `1000` (cộng thêm một số khung của chương trình chính và trình thông dịch), nên Python ném ra `RecursionError` để chặn nguy cơ tràn ngăn xếp bộ nhớ làm sập tiến trình.

## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo: Python 3.14, Windows 10

| n   | Đệ quy (ms) | Vòng lặp (ms) |
| --- | ----------- | ------------- |
| 200 | 0.051       | 0.019         |
| 400 | 0.123       | 0.059         |
| 800 | 0.277       | 0.064         |

| Tiêu chí                | Đệ quy                                                                                                                                          | Vòng lặp                                                                                                     |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Thời gian               | Đều có độ phức tạp tuyến tính theo `n`, nhưng bản đệ quy chậm hơn khoảng 3,5 - 4 lần do tốn chi phí tạo, đẩy và thu hồi từng khung lời gọi hàm. | Nhanh hơn rõ rệt vì toàn bộ phép cộng/trừ diễn ra trực tiếp trên biến tích lũy trong một khung hàm duy nhất. |
| Bộ nhớ phụ              | `O(n)` do mỗi bước đệ quy giữ thêm một khung ngăn xếp chờ trả kết quả.                                                                          | `O(1)` vì chỉ sử dụng một vài biến cục bộ có kích thước cố định bất kể `n` lớn đến đâu.                      |
| An toàn với lịch sử dài | Dễ gặp `RecursionError` khi `n` vượt ngưỡng giới hạn đệ quy của Python (khoảng 1.000 giao dịch).                                                | Rất an toàn với lịch sử dài hàng chục nghìn đến hàng trăm nghìn giao dịch mà không lo tràn call stack.       |

Vì sao không tăng giới hạn đệ quy:

- Gọi `sys.setrecursionlimit()` chỉ nới lỏng ngưỡng kiểm tra của trình thông dịch Python chứ không tự động mở rộng vùng nhớ call stack thực tế do hệ điều hành cấp cho tiến trình; nếu đẩy lên quá cao có thể dẫn đến lỗi tràn bộ nhớ tầng hệ thống và làm sập chương trình đột ngột (không thể bắt bằng `try...except`).
- Tăng giới hạn đệ quy cũng không khắc phục được việc tốn bộ nhớ phụ `O(n)` và hiệu năng kém hơn vòng lặp, trong khi dùng `net_loop` cho lịch sử dài vừa giữ được code gọn rõ vừa đảm bảo an toàn và tốc độ cho ví điện tử.
