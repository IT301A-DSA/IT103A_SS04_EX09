# Phân tích và thiết kế: tra cứu giao dịch theo mã

> Ghi chú: "5 bẫy ở mục 3" của đề không nằm trong các tệp được cung cấp, nên 5 bẫy dưới đây được suy ra từ `kiem_tra.py` và kịch bản chạy thử trong `tim_giao_dich.py`.

**5 bẫy dùng xuyên suốt bài:**

| Bẫy | Mô tả | Xử lý |
|---|---|---|
| B1 | Mã trong danh sách có khoảng trắng hoặc chữ thường (`" mm2402"`, `"MM2403 "`) | `normalize(codes[index])` trước khi so sánh |
| B2 | Mã cần tìm có khoảng trắng hoặc chữ thường (`"mm2405 "`) | `normalize(target)` trước khi so sánh |
| B3 | Mã trùng (`MM2402` xuất hiện 2 lần) | `find_transaction` trả vị trí đầu tiên; `count_matches` đếm đủ; `search_message` cảnh báo trùng |
| B4 | Không có mã, hoặc danh sách rỗng | `-1`, `0` và thông báo "Không tìm thấy giao dịch ..." |
| B5 | Mã nhập vào trống hoặc chỉ có khoảng trắng (`"   "`) | `search_message` báo "Mã giao dịch trống..." trước khi duyệt danh sách |

Ngoài 5 bẫy còn hai ràng buộc: danh sách dài 600 phần tử vẫn chạy được, và không được sửa list đầu vào.

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_transaction` | `codes`: `list[str]`; `target`: `str`; `index`: `int` ≥ 0, mặc định 0 | `int`: vị trí (từ 0) của giao dịch khớp đầu tiên tính từ `index`, ví dụ `find_transaction(CODES, "MM2403") == 2` | B1, B2: vẫn khớp (`"mm2405 "` → 4). B3: vị trí đầu tiên (`MM2402` → 1). B4: `-1` (không có mã, danh sách rỗng, hoặc `index >= len(codes)`). B5: không có quy tắc riêng, mã trống chỉ khớp phần tử trống nếu có; việc chặn mã trống do `search_message` làm |
| `count_matches` | `codes`: `list[str]`; `target`: `str`; `index`: `int` ≥ 0, mặc định 0 | `int` ≥ 0: số giao dịch khớp tính từ `index`, ví dụ `count_matches(CODES, "MM2402") == 2` | B1, B2: tính cả mã khác chữ hoa/thường và khoảng trắng. B3: số lần trùng (≥ 2). B4: `0`. B5: như `find_transaction` |
| `search_message` | `codes`: `list[str]`; `target`: `str` | `str`: `"Tìm thấy MM2405 ở dòng 5."` (dòng = vị trí + 1, mã in theo dạng đã chuẩn hóa) | B1, B2: thông báo luôn ghi mã đã chuẩn hóa (`"mm2405 "` → `MM2405`). B3: `"Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng)."`. B4: `"Không tìm thấy giao dịch MM9999."`. B5: `"Mã giao dịch trống, vui lòng nhập lại."`. Không sửa list đầu vào |

Giả định: `target` và mọi phần tử của `codes` là `str` (hàm `normalize` có sẵn gọi `.strip()` nên không nhận `None` hay số).

## 2. Ba câu hỏi kiểm tra

| Câu hỏi | find_transaction | count_matches |
|---|---|---|
| Cơ sở | Hai cơ sở. (1) `index >= len(codes)`: hết danh sách mà chưa thấy, trả `-1`. (2) `normalize(codes[index]) == normalize(target)`: trả `index` | `index >= len(codes)`: không còn giao dịch nào, trả `0` |
| Phần ghép | Nếu giao dịch hiện tại không khớp thì kết quả của bài toán lớn chính là kết quả của bài toán nhỏ hơn: `return find_transaction(codes, target, index + 1)`. Trả nguyên, không cộng thêm vì `index` đã là vị trí trong list gốc | `current + count_matches(codes, target, index + 1)`, với `current` là 1 nếu giao dịch hiện tại khớp, ngược lại là 0 |
| Tiến về cơ sở | Mỗi lần gọi `index` tăng 1, số phần tử còn lại `len(codes) - index` giảm 1; sau tối đa `n` lần thì `index >= len(codes)` | Giống `find_transaction`: `index` tăng 1 mỗi lần, sau đúng `n` lần chạm cơ sở |

## 3. Cắt list và truyền vị trí

Với `codes[1:]`, mỗi lời gọi tạo một list mới ngắn hơn list hiện tại 1 phần tử. Qua các lời gọi, độ dài list được sao chép là `n-1`, `n-2`, ..., `1`, `0`, cộng lại là `n(n-1)/2` phần tử, tức O(n²). Các list con này còn nằm trong các khung đang chờ ở call stack nên bộ nhớ đỉnh cũng là O(n²) phần tử. Với `index`, list gốc được truyền theo tham chiếu, mỗi lời gọi chỉ thêm một số nguyên.

| Cách | Số phần tử bị sao chép với n giao dịch |
|---|---|
| `codes[1:]` | `(n-1) + (n-2) + ... + 0 = n(n-1)/2`, tức O(n²). Ví dụ n = 600: 179.700 phần tử; n = 5.000: 12.497.500 phần tử (mỗi hàm; `search_message` gọi hai hàm nên gấp đôi) |
| `index` | 0 phần tử (chỉ truyền tham chiếu list và một số nguyên). Số lời gọi vẫn là O(n) |

Ngoài chi phí sao chép, cắt list còn làm vị trí bị lệch: kết quả tìm trong list đã cắt phải cộng bù `+ 1` ở phần ghép, còn với `index` vị trí luôn là vị trí trong list gốc. Vì vậy chọn cách truyền `index`.

## 4. Chạy tay find_transaction(["A", "B", "C"], "C")

`n = 3`, `normalize("C") = "C"`.

| Lời gọi | `index` | So sánh | Hành động | Giá trị trả về |
|---|---|---|---|---|
| 1 | 0 | `3 > 0` nên chưa hết list; `"A" != "C"` | gọi lời gọi 2 với `index = 1` | (chờ) rồi nhận `2`, trả `2` |
| 2 | 1 | `1 < 3`; `"B" != "C"` | gọi lời gọi 3 với `index = 2` | (chờ) rồi nhận `2`, trả `2` |
| 3 | 2 | `2 < 3`; `"C" == "C"` | cơ sở khớp, dừng đệ quy | trả `2` |

Đi xuống: `index` lần lượt là 0, 1, 2. Quay lên: lời gọi 3 trả `2` cho lời gọi 2, lời gọi 2 trả nguyên `2` cho lời gọi 1, lời gọi 1 trả `2` cho nơi gọi. Kết quả cuối: `2`.

## 5. Call stack khi tìm ở dòng 600; trường hợp 5.000 giao dịch

Tìm mã ở dòng 600 (vị trí 599) trong list 600 giao dịch. Lúc sâu nhất, ngăn xếp có 600 khung `find_transaction` (từ `index = 0` đến `index = 599`):

```
đáy ngăn xếp
┌──────────────────────────────────────────────┐
│ <module>                                     │
│ search_message(codes, "MM00599")             │
│ find_transaction(..., index=0)               │
│ find_transaction(..., index=1)               │
│ find_transaction(..., index=2)               │
│          ...  (598 khung ở giữa)             │
│ find_transaction(..., index=598)             │
│ find_transaction(..., index=599)  ← khớp,    │
│                                     trả 599  │
└──────────────────────────────────────────────┘
đỉnh ngăn xếp: tổng 602 khung (600 + search_message + <module>)
```

Khi `index=599` trả `599`, các khung được giải phóng dần từ đỉnh xuống đáy, mỗi khung trả nguyên `599` lên khung dưới. Sau đó `count_matches` chạy trên ngăn xếp đã trống (bắt đầu từ vị trí 599 nên chỉ sâu 2 khung). Giới hạn mặc định của Python là 1.000 khung (`sys.getrecursionlimit()`), nên 602 khung còn an toàn, đúng như mục "600 giao dịch" của `kiem_tra.py`.

**Với 5.000 giao dịch:** tìm mã ở cuối danh sách cần khoảng 5.000 khung, vượt giới hạn 1.000. Đã chạy thử: cả `find_transaction`, `count_matches` và `search_message` đều dừng với `RecursionError: maximum recursion depth exceeded` (thực tế đo được ngưỡng khoảng 995 phần tử). Call stack có kích thước hữu hạn; mỗi lời gọi đang chờ giữ một khung, và Python chặn ở 1.000 khung để tránh tràn bộ nhớ ngăn xếp.

**Đề xuất xử lý:**

1. **Dùng vòng lặp trong sản phẩm thật.** Python không tối ưu tail call, nên duyệt tuần tự bằng `for` cho bộ nhớ phụ O(1) và không có giới hạn độ sâu. Đây là lựa chọn nên dùng cho tổng đài.
2. **Nếu vẫn phải đệ quy, chia đôi khoảng tìm.** Truyền `low` và `high` thay cho `index`: tìm nửa trái trước, không thấy mới tìm nửa phải. Độ sâu chỉ còn O(log n) (đã chạy thử với 5.000 phần tử: độ sâu 14), thời gian vẫn O(n):

   ```python
   def find_in_range(codes, target, low, high):
       if low >= high:
           return -1
       if high - low == 1:
           return low if normalize(codes[low]) == normalize(target) else -1
       middle = (low + high) // 2
       left = find_in_range(codes, target, low, middle)
       if left != -1:
           return left
       return find_in_range(codes, target, middle, high)
   ```
3. **Tăng giới hạn bằng `sys.setrecursionlimit(...)` chỉ là biện pháp tạm.** Nếu đặt quá cao, chương trình có thể sập hẳn vì tràn ngăn xếp của hệ điều hành thay vì báo lỗi gọn.
4. **Bắt `RecursionError` ở `search_message`** để trả thông báo thân thiện ("Dữ liệu quá lớn, vui lòng tra cứu theo cách khác") thay vì làm hỏng cuộc gọi của nhân viên.

## 6. Độ phức tạp

Coi `normalize` là O(1) vì mã giao dịch ngắn. `n` là số giao dịch.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `find_transaction` | O(n): tối đa `n + 1` lời gọi khi không tìm thấy; tốt nhất O(1) khi khớp ngay đầu | O(n): call stack tối đa `n + 1` khung (khớp ở vị trí p thì `p + 1` khung); không sao chép list |
| `count_matches` | Θ(n): luôn `n + 1` lời gọi từ `index = 0` | O(n): call stack `n + 1` khung |
| `search_message` | O(n) | O(n): đỉnh ngăn xếp là `max` chứ không phải tổng, vì `find_transaction` đã trả về trước khi `count_matches` chạy |

**Tổng số lời gọi của `search_message`:**

- Nếu cả hai hàm duyệt từ đầu: tối đa `(n + 1) + (n + 1) = 2n + 2` lời gọi, vẫn là O(n).
- Bài làm này gọi `count_matches(codes, clean_target, position)`, đếm từ vị trí vừa tìm được vì các giao dịch trước đó chắc chắn không khớp. Khi tìm thấy ở vị trí `p`: `(p + 1) + (n - p + 1) = n + 2` lời gọi; khi không tìm thấy: `n + 1` lời gọi (chỉ `find_transaction` chạy); khi mã trống: 0 lời gọi. Đã đo với n = 600: `p = 599` → 602 lời gọi, `p = 0` → 602, không thấy → 601.

Cách cắt list sẽ làm thời gian và bộ nhớ thành O(n²) (xem mục 3).

## 7. Bộ dữ liệu thử

`CODES = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]`. Cột "Kỳ vọng" được tính tay trước khi chạy; cột "Kết quả chạy thật" là kết quả của bài làm, bộ ba `find_transaction / count_matches / search_message`.

| # | Bẫy | `codes` | `target` | Kỳ vọng (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|---|
| 1 | B1 (mã trong list có khoảng trắng) | `CODES` | `"MM2403"` | `2` / `1` / `Tìm thấy MM2403 ở dòng 3.` | `2` / `1` / `Tìm thấy MM2403 ở dòng 3.` |
| 2 | B2 (mã cần tìm có khoảng trắng, chữ thường) | `CODES` | `"mm2405 "` | `4` / `1` / `Tìm thấy MM2405 ở dòng 5.` | `4` / `1` / `Tìm thấy MM2405 ở dòng 5.` |
| 3 | B3 (mã trùng 2 lần) | `CODES` | `"MM2402"` | `1` / `2` / `Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng).` | `1` / `2` / `Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng).` |
| 4 | B4 (không có mã) | `CODES` | `"MM9999"` | `-1` / `0` / `Không tìm thấy giao dịch MM9999.` | `-1` / `0` / `Không tìm thấy giao dịch MM9999.` |
| 5 | B4 (danh sách rỗng) | `[]` | `"MM2401"` | `-1` / `0` / `Không tìm thấy giao dịch MM2401.` | `-1` / `0` / `Không tìm thấy giao dịch MM2401.` |
| 6 | B5 (mã trống) | `CODES` | `"   "` | `-1` / `0` / `Mã giao dịch trống, vui lòng nhập lại.` | `-1` / `0` / `Mã giao dịch trống, vui lòng nhập lại.` |
| 7 | B1 + B2 + B3 (trùng 3 lần, nhiều biến thể) | `["mm1 ", "MM2", " MM1", "Mm1"]` | `"MM1"` | `0` / `3` / `Tìm thấy MM1 ở dòng 1 (mã xuất hiện 3 lần, cần kiểm tra trùng).` | `0` / `3` / `Tìm thấy MM1 ở dòng 1 (mã xuất hiện 3 lần, cần kiểm tra trùng).` |
| 8 | Danh sách dài | 600 mã `MM00000` ... `MM00599` | `"MM00599"` | `599` / `1` / `Tìm thấy MM00599 ở dòng 600.` | `599` / `1` / `Tìm thấy MM00599 ở dòng 600.` |

Ở dòng 6, `find_transaction` và `count_matches` không được `search_message` gọi (đã chặn mã trống từ đầu); hai giá trị `-1` / `0` là kết quả khi gọi trực tiếp hai hàm này.

Kết quả chạy `python kiem_tra.py`: 5/5 mục ĐẠT. `python tim_giao_dich.py` in đúng 6 dòng của kịch bản chạy thử.