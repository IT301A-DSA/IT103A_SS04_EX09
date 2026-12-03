"""Tra cứu giao dịch theo mã cho tổng đài chăm sóc khách hàng ví MoMo."""


def normalize(code):
    """Có sẵn. Chuẩn hóa mã giao dịch: bỏ khoảng trắng hai đầu, đổi sang chữ in hoa."""
    return code.strip().upper()


def find_transaction(codes, target, index=0):
    """Vị trí (bắt đầu từ 0) của giao dịch đầu tiên, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa; không có thì -1."""
    # Cơ sở 1: đã đi qua hết danh sách mà chưa thấy mã nào khớp
    if index >= len(codes):
        return -1
    # Cơ sở 2: giao dịch ở vị trí index khớp mã cần tìm, đây là lần khớp đầu tiên
    if normalize(codes[index]) == normalize(target):
        return index
    # Phần ghép: vị trí đã là vị trí trong danh sách gốc nên trả nguyên kết quả của bài toán nhỏ hơn
    return find_transaction(codes, target, index + 1)


def count_matches(codes, target, index=0):
    """Số giao dịch, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa."""
    # Cơ sở: hết danh sách thì không còn giao dịch nào để đếm
    if index >= len(codes):
        return 0
    # Phần ghép: giao dịch hiện tại (1 nếu khớp, 0 nếu không) cộng với số khớp ở phần còn lại
    current = 1 if normalize(codes[index]) == normalize(target) else 0
    return current + count_matches(codes, target, index + 1)


def search_message(codes, target):
    """Thông báo cho nhân viên tổng đài."""
    clean_target = normalize(target)
    # Mã nhập vào trống: báo ngay, không cần duyệt danh sách
    if clean_target == "":
        return "Mã giao dịch trống, vui lòng nhập lại."

    position = find_transaction(codes, clean_target)
    if position == -1:
        return f"Không tìm thấy giao dịch {clean_target}."

    # Các giao dịch trước position chắc chắn không khớp nên chỉ cần đếm từ position
    total = count_matches(codes, clean_target, position)
    line = position + 1  # nhân viên đếm dòng từ 1, còn vị trí trong list đếm từ 0
    if total > 1:
        return f"Tìm thấy {clean_target} ở dòng {line} (mã xuất hiện {total} lần, cần kiểm tra trùng)."
    return f"Tìm thấy {clean_target} ở dòng {line}."


if __name__ == "__main__":
    codes = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]
    print(search_message(codes, "MM2403"))
    print(search_message(codes, "mm2405 "))
    print(search_message(codes, "MM2402"))
    print(search_message(codes, "MM9999"))
    print(search_message([], "MM2401"))
    print(search_message(codes, "   "))