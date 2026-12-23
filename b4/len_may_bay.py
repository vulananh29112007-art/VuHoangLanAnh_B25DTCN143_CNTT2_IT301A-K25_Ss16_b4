"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""
import re

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    cleaned = text.strip().upper()
    match = re.fullmatch(r"(\d+)([A-F])", cleaned)
    if not match:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")

    row = int(match.group(1))
    letter = match.group(2)
    if not (1 <= row <= 40):
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return row, letter


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    cleaned = name.strip().lower()
    for index, group_name in enumerate(GROUPS):
        if group_name.lower() == cleaned:
            return index
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    code = ticket.strip().upper()
    if not re.fullmatch(r"VJ\d{4}", code):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")

    for existing in passengers:
        if existing[0].strip().upper() == code:
            raise ValueError(f"Hành khách đã check-in: {code}")

    standard_group = GROUPS[group_rank(group)]
    row, letter = parse_seat(seat)
    standard_seat = f"{row}{letter}"

    for existing in passengers:
        if existing[2].strip().upper() == standard_seat:
            raise ValueError(f"Ghế {standard_seat} đã có người")

    passengers.append([code, standard_group, standard_seat])
    return code


def _boarding_key(passenger):
    """Khóa 3 tiêu chí: (thứ tự nhóm tăng, hàng ghế giảm, chữ ghế tăng)."""
    row, letter = parse_seat(passenger[2])
    return (group_rank(passenger[1]), -row, letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    result = [p[:] for p in passengers]
    for i in range(1, len(result)):
        key = result[i]
        key_order = _boarding_key(key)
        j = i - 1
        while j >= 0 and _boarding_key(result[j]) > key_order:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = key
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    n = len(passengers)
    try:
        k = int(str(k_text).strip())
    except ValueError:
        raise ValueError(f"Số khách phải từ 1 đến {n}")

    if not (1 <= k <= n):
        raise ValueError(f"Số khách phải từ 1 đến {n}")

    ordered = boarding_order(passengers)
    invited_codes = [p[0] for p in ordered[:k]]
    invited_set = set(invited_codes)
    passengers[:] = [p for p in passengers if p[0] not in invited_set]
    return invited_codes
