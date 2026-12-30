# Phân tích và thiết kế: báo cáo doanh thu theo tuần và so với kỳ trước

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `period_total` | `prefix: list[int]`, `first_day: int`, `last_day: int` | `int` (tổng từ `first_day` đến `last_day`) | Bẫy 1: tính đúng gồm 2 đầu. Bẫy 2 (ngoài `[1, n]` hoặc `first_day > last_day`): báo `ValueError("khoảng ngày không hợp lệ")` |
| `week_totals` | `prefix: list[int]` | `list[int]` (tổng từng tuần 7 ngày) | Bẫy 3: sổ rỗng trả `[]`; tuần cuối thiếu ngày vẫn tính phần còn lại |
| `growth` | `prefix: list[int]`, `first_day: int`, `last_day: int` | `tuple[int, int, int]` `(hiện tại, kỳ trước, chênh lệch)` | Bẫy 4 (kỳ trước chạm/vượt đầu sổ `< 1`): trả `(hiện tại, None, None)`. Bẫy 2: báo `ValueError` |
| `period_line` | `prefix: list[int]`, `first_day: int`, `last_day: int` | `str` `"Ngày a đến b: x triệu, kỳ trước y, chênh ±d"` | Bẫy 4: `"... chưa đủ dữ liệu kỳ trước"`. Bẫy 2: `"Ngày a đến b: khoảng ngày không hợp lệ"` |
| `report` | `revenue: list[int]`, `periods: list[tuple[int, int]]` | `list[str]` (dòng đầu là các tuần, sau đó là từng kỳ) | Bẫy 3: sổ rỗng dòng đầu là `"Chưa có doanh thu"`. Bẫy 2: kỳ sai chỉ ghi lỗi dòng đó |

## 2. Đổi ngày trên lịch sang phép trừ trên prefix

Gọi n = len(revenue) = len(prefix) - 1.

| Cần tính | Đoạn revenue[lo:hi] | Phép trừ | Điều kiện |
|---|---|---|---|
| kỳ `first_day` đến `last_day` | `revenue[first_day - 1 : last_day]` | `prefix[last_day] - prefix[first_day - 1]` | `1 <= first_day <= last_day <= n` |
| tuần thứ `w` (bắt đầu từ 1) | `revenue[7*(w-1) : min(7*w, n)]` | `prefix[min(7*w, n)] - prefix[7*(w-1)]` | `1 <= 7*(w-1) + 1 <= n` |
| kỳ liền trước | `revenue[prev_first - 1 : prev_last]` với `L = last_day - first_day + 1`, `prev_first = first_day - L`, `prev_last = first_day - 1` | `prefix[prev_last] - prefix[prev_first - 1]` | `prev_first >= 1` (tức `first_day - (last_day - first_day + 1) >= 1`) |

## 3. Mảng cộng dồn của 16 ngày và ba kỳ chạy tay

Dữ liệu 16 ngày mẫu: `[42, 38, 51, 60, 75, 80, 47, 39, 55, 63, 70, 88, 91, 52, 44, 58]`
`prefix` (dài 17): `[0, 42, 80, 131, 191, 266, 346, 393, 432, 487, 550, 620, 708, 799, 851, 895, 953]`
Chạy tay 3 kỳ:
  Ngày 8 đến 14 (`L = 7`): hiện tại = `prefix[14] - prefix[7]` = `851 - 393 = 458`. Kỳ trước: ngày 1 đến 7 = `prefix[7] - prefix[0]` = `393 - 0 = 393`. Chênh lệch: `458 - 393 = +65`.
  Ngày 15 đến 16 (`L = 2`): hiện tại = `prefix[16] - prefix[14]` = `953 - 851 = 102`. Kỳ trước: ngày 13 đến 14 = `prefix[14] - prefix[12]` = `851 - 708 = 143`. Chênh lệch: `102 - 143 = -41`.
Ngày 3 đến 5 (`L = 3`): hiện tại = `prefix[5] - prefix[2]` = `266 - 80 = 186`. Kỳ trước: `prev_first = 3 - 3 = 0 < 1` → không đủ dữ liệu (`None, None`).

## 4. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `period_total(prefix, 2, 2)` (Bẫy 1) | `38` | `38` |
| `period_line(prefix, 5, 3)` (Bẫy 2) | `"Ngày 5 đến 3: khoảng ngày không hợp lệ"` | `"Ngày 5 đến 3: khoảng ngày không hợp lệ"` |
| `period_line(prefix, 0, 4)` (Bẫy 2) | `"Ngày 0 đến 4: khoảng ngày không hợp lệ"` | `"Ngày 0 đến 4: khoảng ngày không hợp lệ"` |
| `report([], [(1, 1)])` (Bẫy 3) | `['Chưa có doanh thu', 'Ngày 1 đến 1: khoảng ngày không hợp lệ']` | `['Chưa có doanh thu', 'Ngày 1 đến 1: khoảng ngày không hợp lệ']` |
| `growth(prefix, 2, 2)` (Bẫy 4) | `(38, 42, -4)` | `(38, 42, -4)` |
| `growth(prefix, 3, 5)` (Bẫy 4) | `(186, None, None)` | `(186, None, None)` |
| `report` với `n = 100.000, q = 100.000` (Bẫy 5) | Hoàn thành `< 2` giây, trả về `100.001` dòng | Pass (`pytest -q` xanh 6/6) |

## 5. Độ phức tạp

Dùng mảng cộng dồn (`report`): Dựng `prefix` mất O(n), tính `week_totals` mất O(n/7) = O(n), xử lý n kỳ (mỗi kỳ 1–2 phép trừ O(1)) mất O(n).
  Thời gian: O(n + q). Với n = 10^5, q = 10^5, chỉ khoảng vài trăm nghìn phép tính (~chạy xong trong chưa đầy 1 giây).
  Không gian: O(n + q) để lưu `prefix` và danh sách kết quả.
So với cách cộng lại từ đầu: Mỗi kỳ duyệt lại tối đa $n$ phần tử, tổng thời gian O(n x q). Với n = 10^5, q = 10^5, số phép tính lên tới 10^{10} (quá chậm, vượt xa giới hạn 2 giây).