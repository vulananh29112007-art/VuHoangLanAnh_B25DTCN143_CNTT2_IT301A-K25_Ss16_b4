# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem thứ tự lên máy bay** | Lựa chọn `"1"` (`str`) | In từng dòng trên bản chép đã xếp theo 3 tiêu chí dạng `<stt>. <mã vé> \| <nhóm> \| ghế <ghế>`, ví dụ `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B`. | - **Ba khóa xếp:** đúng thứ tự `Hỗ trợ đặc biệt` -> `SkyBoss` -> `Thường`, trong cùng nhóm hàng lớn trước (`31` trước `12`), cùng hàng chữ nhỏ trước (`31A` trước `31F`).<br>- **Không sửa danh sách gốc:** chỉ xem không làm thay đổi thứ tự check-in ban đầu trong `passengers`.<br>- **Không còn ai chờ:** in `Không còn khách chờ`. |
| **2. Check-in hành khách** | Lựa chọn `"2"`, sau đó nhập:<br>- `ticket: str` (`Mã vé: `)<br>- `group: str` (`Nhóm (...): `)<br>- `seat: str` (`Ghế: `) | Chuẩn hóa mã vé viết hoa, nhóm đúng chuẩn, ghế viết hoa (ví dụ `vj1007`, `thường`, `25d` -> `VJ1007`, `Thường`, `25D`), thêm vào danh sách và in `Đã check-in <MÃ>`. | - **Viết khác kiểu** (`" vj1007 "`, `" skyboss "`, `" 31f "`): vẫn chấp nhận và chuẩn hóa.<br>- **Mã vé sai định dạng** (`VN1008`, `VJ123`): in `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`.<br>- **Trùng mã vé** (`vj1002` trùng `VJ1002`): in `Lỗi: Hành khách đã check-in: VJ1002`.<br>- **Nhóm sai** (`VIP`): in `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`.<br>- **Ghế sai** (`0A`, `41A`, `12G`, `A12`): in `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`.<br>- **Trùng ghế** (`31f` trùng `31F`): in `Lỗi: Ghế 31F đã có người`. |
| **3. Mời khách lên máy bay** | Lựa chọn `"3"`, sau đó nhập `k_text: str` (`Số khách mời lên máy bay: `) | Lấy đúng `k` khách đứng đầu theo thứ tự lên máy bay, xóa khỏi danh sách chờ và in `Mời lên máy bay: <mã1>, <mã2>, ...`. | - **Mời quá số khách / `k = 0` / chữ** (`"0"`, `"9"`, `"x"` khi còn `n` khách): in `Lỗi: Số khách phải từ 1 đến <n>`, không xóa ai.<br>- **Danh sách rỗng:** in `Không còn khách chờ`. |
| **4. Thoát / Lựa chọn khác** | Lựa chọn `"4"` hoặc chuỗi khác (`"6"`, `""`...) | Với `"4"`: in `Còn <số khách> khách chờ. Tạm biệt!` và kết thúc chương trình. | - **Lựa chọn ngoài `1..4`:** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và quay lại menu chính. |

## 2. Luồng chương trình

```text
Bắt đầu main():
  passengers <- make_passengers()
  Lặp vô hạn:
    Gọi show_menu()
    choice <- input("Chọn chức năng (1-4): ").strip()
    Thử (try):
      Nếu choice == "1":
        Nếu passengers rỗng -> in "Không còn khách chờ"
        Ngược lại -> duyệt boarding_order(passengers) từ stt 1, in "<stt>. <mã> | <nhóm> | ghế <ghế>"
      Nếu choice == "2":
        Đọc ticket, group, seat
        added_code <- check_in(passengers, ticket, group, seat)
        In f"Đã check-in {added_code}"
      Nếu choice == "3":
        Nếu passengers rỗng -> in "Không còn khách chờ"
        Ngược lại:
          Đọc k_text
          invited <- board(passengers, k_text)
          In f"Mời lên máy bay: {', '.join(invited)}"
      Nếu choice == "4":
        In f"Còn {len(passengers)} khách chờ. Tạm biệt!"
        Thoát vòng lặp (break)
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    Bắt ValueError as error:
      In f"Lỗi: {error}"
```

## 3. Khóa so sánh ba tiêu chí

Để sắp xếp hành khách theo đúng quy tắc ưu tiên của Vietjet Air chỉ bằng một phép so sánh tuple trong Python, hàm `_boarding_key(passenger)` tạo bộ 3 phần tử:

```python
(group_rank(passenger[1]), -row, letter)
```

Cách hoạt động của từng thành phần khi xếp tăng dần:
1. **`group_rank(passenger[1])` (tăng dần):** Ánh xạ `"Hỗ trợ đặc biệt" -> 0`, `"SkyBoss" -> 1`, `"Thường" -> 2`. Vì `0 < 1 < 2`, nhóm ưu tiên cao hơn luôn đứng trước.
2. **`-row` (đảo dấu để giảm dần theo hàng):** Khi hai khách cùng nhóm, ta muốn hàng ghế lớn hơn (cuối máy bay) lên trước để tránh ùn tắc lối đi. Bằng cách lấy `-row`, hàng `31` thành `-31` và hàng `12` thành `-12`. Vì `-31 < -12`, phép so sánh tăng dần tự động đưa hàng `31` lên trước hàng `12`.
3. **`letter` (tăng dần):** Khi hai khách cùng nhóm và cùng hàng ghế, chữ ghế `'A'` đến `'F'` được so sánh theo bảng chữ cái (`'A' < 'B' < ... < 'F'`), nên `31A` đứng trước `31F`.

Python so sánh hai tuple từng phần tử từ trái sang phải: chỉ xét tiêu chí sau khi tiêu chí trước bằng nhau, giúp mã nguồn gọn và đồng nhất.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước
1. Tạo bản sao `result = [p[:] for p in passengers]` để giữ nguyên thứ tự check-in gốc của `passengers`.
2. Với `i` chạy từ `1` đến `len(result) - 1`:
   - Lưu `key = result[i]` và khóa `key_order = _boarding_key(key)`.
   - Đặt `j = i - 1`.
   - Trong khi `j >= 0` và `_boarding_key(result[j]) > key_order`:
     - Dịch `result[j]` sang phải: `result[j + 1] = result[j]`.
     - Giảm `j` đi `1`.
   - Chèn `key` vào vị trí `j + 1`: `result[j + 1] = key`.
3. Trả về `result`.

### Lưu đồ thuật toán

```mermaid
flowchart TD
    A["Bắt đầu: tạo bản sao result từ passengers"] --> B["i = 1"]
    B --> C{"i < len(result)?"}
    C -- "Không" --> D["Trả về result"]
    C -- "Có" --> E["key = result[i], key_order = _boarding_key(key), j = i - 1"]
    E --> F{"j >= 0 và _boarding_key(result[j]) > key_order?"}
    F -- "Có" --> G["result[j + 1] = result[j]; j = j - 1"]
    G --> F
    F -- "Không" --> H["result[j + 1] = key; i = i + 1"]
    H --> C
```

### Chạy tay trên 6 khách mẫu của `make_passengers()`

Danh sách ban đầu (kèm khóa `(nhóm, -hàng, chữ)`):
- `VJ1001` (`Thường`, `12C`) -> `(2, -12, 'C')`
- `VJ1002` (`SkyBoss`, `2A`) -> `(1, -2, 'A')`
- `VJ1003` (`Thường`, `31F`) -> `(2, -31, 'F')`
- `VJ1004` (`Hỗ trợ đặc biệt`, `18B`) -> `(0, -18, 'B')`
- `VJ1005` (`Thường`, `31A`) -> `(2, -31, 'A')`
- `VJ1006` (`SkyBoss`, `1C`) -> `(1, -1, 'C')`

| Lượt | Khách đang xét (`key`) | Khóa | Dịch sang phải | Danh sách sau lượt |
|---|---|---|---|---|
| Ban đầu | — | — | — | `[VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006]` |
| Lượt 1 (`i = 1`) | `VJ1002` (`SkyBoss`, `2A`) | `(1, -2, 'A')` | `VJ1001` | `[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006]` |
| Lượt 2 (`i = 2`) | `VJ1003` (`Thường`, `31F`) | `(2, -31, 'F')` | `VJ1001` | `[VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006]` |
| Lượt 3 (`i = 3`) | `VJ1004` (`Hỗ trợ đặc biệt`, `18B`) | `(0, -18, 'B')` | `VJ1001, VJ1003, VJ1002` | `[VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006]` |
| Lượt 4 (`i = 4`) | `VJ1005` (`Thường`, `31A`) | `(2, -31, 'A')` | `VJ1001, VJ1003` | `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006]` |
| Lượt 5 (`i = 5`) | `VJ1006` (`SkyBoss`, `1C`) | `(1, -1, 'C')` | `VJ1001, VJ1003, VJ1005` | `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]` |
