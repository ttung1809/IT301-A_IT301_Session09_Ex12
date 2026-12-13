# Phân tích và thiết kế — `RecentlyViewed`

## 1. Phân tích Input / Output

`RecentlyViewed` giữ tối đa `limit` mã sản phẩm, **mới nhất ở đầu danh sách**.
Mã sản phẩm được chuẩn hóa bằng `strip().upper()` trước khi so sánh/lưu.

| Phương thức | Đầu vào | Kết quả bình thường | Trong các bẫy |
|---|---|---|---|
| `RecentlyViewed(limit)` | `limit`: số nguyên dương | Tạo đối tượng có `deque(maxlen=limit)` rỗng. | **Bẫy 5:** `0`, `-1`, `2.5`, `"3"` (và cả `True` vì `type(True) is bool`) → `ValueError("Giới hạn phải là số nguyên dương")`; không tạo được đối tượng. |
| `view(product)` | `product`: chuỗi mã sản phẩm, có thể thường/hoa, thừa khoảng trắng | Chuẩn hóa mã, đưa mã lên đầu; nếu deque đầy thì tự bỏ sản phẩm cũ nhất. Trả `None`. | **Bẫy 1:** mã đã có → bỏ bản cũ rồi đưa lên đầu, độ dài không đổi, không trùng. **Bẫy 2:** `"sp01"`, `" SP01 "` → cùng `"SP01"`; `"   "`, `""` → bỏ qua, danh sách giữ nguyên. **Bẫy 3:** `limit = 1` → luôn chỉ còn mã vừa xem. **Bẫy 5:** xem 200.000 lần vẫn phải nhanh. |
| `items()` | không có (chỉ `self`) | Trả `list[str]` mới, thứ tự mới nhất → cũ nhất. Hàng rỗng → `[]`. | Danh sách trả về là bản sao: người gọi sửa list không ảnh hưởng deque bên trong. |
| `set_limit(limit)` | `limit`: số nguyên dương | Đổi giới hạn. Giảm → chỉ giữ `limit` sản phẩm mới nhất. Tăng → giữ nguyên danh sách hiện có, lần xem sau mới dài thêm. Trả `None`. | **Bẫy 4:** `4 → 2` giữ 2 sản phẩm mới nhất; `2 → 3` rồi xem thêm thì danh sách dài tới 3. **Bẫy 5:** `0`, `-1`, `2.5`, `"3"` → `ValueError` và **danh sách giữ nguyên** (kiểm tra trước khi thay deque). |
| `clear()` | không có | Xóa toàn bộ lịch sử, `items()` → `[]`; giới hạn hiện tại được giữ nguyên. Trả `None`. | Sau khi xóa, xem tiếp thì danh sách bắt đầu lại từ đầu với giới hạn hiện tại. |

## 2. Đầu nào là "mới nhất"? `maxlen` bỏ phía nào?

Chọn **đầu bên trái của deque là mới nhất**:

```text
deque:  [ mới nhất .............................. cũ nhất ]
         appendleft()  →                            ← tự bỏ khi đầy
```

- `view` dùng `appendleft(code)` để đưa sản phẩm vừa xem vào đầu trái.
- `deque(maxlen=N)` khi đầy sẽ bỏ phần tử ở **đầu đối diện với đầu vừa thêm**. Vì thêm ở trái nên deque bỏ ở **phải**.
- Thứ tự deque luôn là trái → phải = mới nhất → cũ nhất, nên phần tử bị bỏ ở phải **đúng là sản phẩm cũ nhất**. Do đó `items()` chỉ cần `list(self._items)` là ra đúng thứ tự hiển thị.

**Bẫy của Lesson 04, mục 4.2:** nếu đã quy ước mới nhất ở trái mà lại thêm sản phẩm mới bằng `append` (bên phải), thì khi deque đầy, `maxlen` sẽ bỏ phần tử ở **trái — tức là sản phẩm mới nhất vừa xem**, còn các sản phẩm cũ vẫn nằm lại. Vì vậy phải thêm vào đúng phía đối diện với phía bị `maxlen` loại bỏ.

## 3. Các bước của `view` và chạy tay ví dụ mục 2.3

### Các bước khi sản phẩm đã có

1. `code = product.strip().upper()` — bỏ khoảng trắng hai đầu, đổi chữ in hoa.
2. Nếu `code` rỗng → `return`, không thay đổi gì.
3. Nếu `code in self._items` → `self._items.remove(code)` để xóa bản cũ (O(N)).
4. `self._items.appendleft(code)` — đưa bản mới lên đầu (O(1)).
5. Nếu là sản phẩm mới và deque đã đầy, `appendleft` tự đẩy sản phẩm cũ nhất ở phải ra ngoài.
6. Trả `None`.

Với sản phẩm đã có, bước 3 làm deque giảm 1 phần tử rồi bước 4 thêm lại, nên **độ dài không đổi** và **không có bản trùng**.

### Chạy tay với giới hạn 3

| Lượt | `view` | Mã sau chuẩn hóa | Trước lượt | Hành động | Sau lượt |
|---|---|---|---|---|---|
| 1 | `SP01` | `SP01` | `[]` | thêm trái | `['SP01']` |
| 2 | `sp02` | `SP02` | `['SP01']` | thêm trái | `['SP02', 'SP01']` |
| 3 | `' SP03 '` | `SP03` | `['SP02', 'SP01']` | thêm trái | `['SP03', 'SP02', 'SP01']` |
| 4 | `SP04` | `SP04` | `['SP03', 'SP02', 'SP01']` | đầy → thêm trái, bỏ phải (`SP01`) | `['SP04', 'SP03', 'SP02']` |
| 5 | `SP02` | `SP02` | `['SP04', 'SP03', 'SP02']` | đã có → xóa `SP02`, thêm trái | `['SP02', 'SP04', 'SP03']` |
| 6 | `'   '` | `''` | `['SP02', 'SP04', 'SP03']` | rỗng → bỏ qua | `['SP02', 'SP04', 'SP03']` |

Khớp đúng kết quả mục 2.3. Tiếp tục: `set_limit(2)` → `['SP02', 'SP04']`;
`set_limit(5)` giữ nguyên; `view('SP09')` → `['SP09', 'SP02', 'SP04']`.

## 4. `set_limit` khi `maxlen` không đổi được

`maxlen` là thuộc tính **chỉ đọc** của `deque`; gán `self._items.maxlen = limit` sẽ báo
`AttributeError`. Vì vậy `set_limit` tạo một deque mới:

1. Kiểm tra `limit` bằng cùng quy tắc với `__init__`. Nếu sai → `ValueError`, **chưa đụng tới deque cũ**, nên danh sách giữ nguyên.
2. Nếu `limit` nhỏ hơn số phần tử hiện có: chỉ lấy `limit` phần tử đầu tiên (mới nhất) bằng `islice`.
3. Tạo `deque(..., maxlen=limit)` mới và gán lại `self._items`. Nếu `limit` lớn hơn hoặc bằng số phần tử, toàn bộ danh sách được giữ.

**Vì sao phải cắt bằng `islice` trước?** Nếu viết `deque(self._items, maxlen=limit)` khi giảm giới hạn, constructor thêm các phần tử theo thứ tự trái → phải và khi vượt `maxlen` sẽ bỏ ở **trái** — tức là bỏ các sản phẩm **mới nhất**, giữ lại sản phẩm cũ. Sai yêu cầu. Cắt trước bằng `islice(self._items, limit)` bảo đảm chỉ giữ đúng `limit` sản phẩm mới nhất.

## 5. Chi phí kiểm tra "đã có" và vì sao test dùng giới hạn 20

- `code in self._items` là tìm tuyến tính trên deque: tệ nhất **N phép so sánh bằng** (N = `limit`). Nếu mã đã có, `remove` quét thêm tối đa N vị trí. Vì vậy một lượt `view` là **O(N)**.
- Test hiệu năng dùng `limit = 20` (đúng giới hạn mặc định của ứng dụng) cho 200.000 lượt xem: mỗi lượt tối đa vài chục phép so sánh, tổng chỉ cỡ vài triệu phép, phù hợp để kiểm tra trong 2 giây. Đây cũng là mô hình đúng của bài toán: danh sách trên điện thoại **nhỏ và bị chặn**.
- Nếu dùng giới hạn khổng lồ (ví dụ 200.000) thì mỗi lượt O(N) sẽ thành O(N²) và không thể đạt 2 giây. Bài này không cần cấu trúc hash; nếu cần O(1) trung bình mới phải thêm `set`/`dict` để kiểm tra tồn tại, đổi lại phải đồng bộ khi deque tự loại phần tử.

## 6. So sánh với `list.insert(0, ...)`

| Thao tác | `list` (mới nhất ở đầu) | `deque` (mới nhất ở trái) |
|---|---|---|
| Kiểm tra đã có (`in`) | O(N) | O(N) |
| Đưa sản phẩm đã có lên đầu | `remove` O(N) + `insert(0)` O(N) dịch toàn bộ phần tử | `remove` O(N) + `appendleft` O(1) |
| Thêm sản phẩm mới lên đầu | `insert(0)` O(N) dịch toàn bộ phần tử | `appendleft` O(1) |
| Bỏ sản phẩm cũ nhất | `pop()` O(1) nếu cũ nhất ở cuối | `maxlen` tự bỏ ở phải, O(1) |
| Hiển thị | duyệt list O(N) | `list(deque)` O(N) |

`list.insert(0, ...)` phải dời toàn bộ N phần tử mỗi lần thêm, còn `deque.appendleft`
chỉ thao tác trên một khối ở đầu. Vì vậy Lesson 04 khuyên dùng `deque` cho hàng đợi:
thao tác ở hai đầu là O(1), không có việc dịch phần tử như `insert(0, ...)`/`pop(0)`.
Trong bài này, chi phí O(N) còn lại chỉ là bước tìm/xóa bản cũ, chấp nhận được vì N nhỏ.

## 7. Bộ dữ liệu thử

Kết quả mong đợi được tính tay trước khi chạy; cột cuối là kết quả thật của bài làm
(chạy trên Python 3.14.5, Windows).

| # | Bẫy | Dữ liệu / thao tác | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Bẫy 1 — xem lại | `limit=3`; view `A`, `B`, `C`, `A` | `['A', 'C', 'B']`; dài 3, không trùng | `['A', 'C', 'B']`; dài 3, không trùng |
| 2 | Bẫy 2 — chuẩn hóa | `limit=3`; view `"sp01"`, `" SP01 "`, `"   "`, `""` | `['SP01']` | `['SP01']` |
| 3 | Bẫy 3 — giới hạn 1 | `limit=1`; view `A`, `B` | `['B']` | `['B']` |
| 4 | Bẫy 4 — đổi giới hạn | `limit=4`; view `A`,`B`,`C`,`D`; `set_limit(2)`; `set_limit(3)`; view `E`, `F` | sau giảm: `['D', 'C']`; sau tăng và xem: `['F', 'E', 'D']` | `['D', 'C']`; `['F', 'E', 'D']` |
| 5 | Bẫy 5 — giới hạn sai khi tạo | `0`, `-1`, `2.5`, `"3"` | mỗi giá trị → `ValueError("Giới hạn phải là số nguyên dương")` | cả 4 đều báo đúng `ValueError` |
| 6 | Bẫy 5 — giới hạn sai khi đổi | `limit=3`; view `A`,`B`,`C`; `set_limit(0)` | `ValueError`; danh sách vẫn `['C', 'B', 'A']` | `ValueError`; danh sách vẫn `['C', 'B', 'A']` |
| 7 | Bẫy 5 — nhiều lượt xem | `limit=20`; 200.000 lần view `SP{k % 50}` | `items()[:2] == ['SP49', 'SP48']`; dưới 2 giây | `['SP49', 'SP48']`; khoảng **0,12 giây** |
| 8 | Bình thường + `clear` | `limit=2`; view `A`; `clear()`; view `B` | sau `clear`: `[]`; sau view `B`: `['B']` | `[]`; `['B']` |

## 8. Độ phức tạp

| Thao tác | Thời gian | Bộ nhớ | Ghi chú |
|---|---|---|---|
| `view` | **O(N)** | O(1) thêm | `in` và `remove` quét deque (N = `limit`); `appendleft` O(1). |
| `items` | **O(N)** | O(N) cho list trả về | Sao chép N phần tử để trả bản sao. |
| `set_limit` | **O(N)** | O(N) cho deque mới | Kiểm tra O(1); sao chép/cắt tối đa N phần tử. |
| `clear` | O(N) | O(1) | Bỏ tham chiếu tới N phần tử. |
| Không gian toàn bộ | — | **O(N)** | Tối đa `limit` mã sản phẩm. |

Vì `N` là giới hạn do khách đặt và mặc định chỉ 20, chi phí O(N) mỗi lượt xem là
rất nhỏ (200.000 lượt khoảng 0,12 giây). Cái đáng lo hơn là O(N) do **dịch chuyển**
phần tử của list; deque tránh được việc đó, còn phép quét N phần tử chỉ để kiểm tra
trùng là chấp nhận được với một danh sách ngắn trên điện thoại.

## 9. Kết quả chạy

`python xem_gan_day.py`:

```text
Xem 'SP01'    -> ['SP01']
Xem 'sp02'    -> ['SP02', 'SP01']
Xem ' SP03 '  -> ['SP03', 'SP02', 'SP01']
Xem 'SP04'    -> ['SP04', 'SP03', 'SP02']
Xem 'SP02'    -> ['SP02', 'SP04', 'SP03']
Xem '   '     -> ['SP02', 'SP04', 'SP03']
Giới hạn 2: ['SP02', 'SP04']
Giới hạn 5, xem SP09: ['SP09', 'SP02', 'SP04']
```

`pytest -q`: **8 passed**.
