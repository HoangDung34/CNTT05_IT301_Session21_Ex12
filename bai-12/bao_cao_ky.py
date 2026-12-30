"""Báo cáo doanh thu theo tuần và so sánh với kỳ liền trước cho chủ khách sạn trên iVIVU: mảng cộng dồn."""


def build_prefix(revenue):
    """Mảng cộng dồn dài len(revenue) + 1: prefix[0] = 0, prefix[k] = tổng doanh thu k ngày đầu."""
    prefix = [0] * (len(revenue) + 1)
    for i, value in enumerate(revenue, start=1):
        prefix[i] = prefix[i - 1] + value
    return prefix


def period_total(prefix, first_day, last_day):
    """Tổng từ ngày first_day đến hết ngày last_day (ngày đếm từ 1); khoảng sai báo ValueError("khoảng ngày không hợp lệ")."""
    n = len(prefix) - 1
    if not (1 <= first_day <= last_day <= n):
        raise ValueError("khoảng ngày không hợp lệ")
    return prefix[last_day] - prefix[first_day - 1]


def week_totals(prefix):
    """List tổng doanh thu từng tuần 7 ngày kể từ ngày 1; tuần cuối có thể ít hơn 7 ngày."""
    n = len(prefix) - 1
    totals = []
    for start in range(1, n + 1, 7):
        end = min(start + 6, n)
        totals.append(period_total(prefix, start, end))
    return totals


def growth(prefix, first_day, last_day):
    """Trả (tổng kỳ này, tổng kỳ liền trước cùng số ngày, chênh lệch); kỳ trước không nằm trọn trong sổ thì trả (tổng kỳ này, None, None)."""
    current = period_total(prefix, first_day, last_day)
    length = last_day - first_day + 1
    prev_first = first_day - length
    prev_last = first_day - 1

    if prev_first < 1:
        return (current, None, None)

    previous = period_total(prefix, prev_first, prev_last)
    return (current, previous, current - previous)


def period_line(prefix, first_day, last_day):
    """Dòng báo cáo của một kỳ; khoảng sai thì ghi "khoảng ngày không hợp lệ" thay vì dừng chương trình."""
    try:
        current, previous, diff = growth(prefix, first_day, last_day)
    except ValueError as error:
        return f"Ngày {first_day} đến {last_day}: {error}"

    if previous is None:
        return f"Ngày {first_day} đến {last_day}: {current} triệu, chưa đủ dữ liệu kỳ trước"
    return f"Ngày {first_day} đến {last_day}: {current} triệu, kỳ trước {previous}, chênh {diff:+d}"


def report(revenue, periods):
    """Dòng đầu là tổng từng tuần, sau đó mỗi kỳ một dòng; mảng cộng dồn chỉ dựng một lần."""
    prefix = build_prefix(revenue)
    weeks = week_totals(prefix)

    if not weeks:
        header = "Chưa có doanh thu"
    else:
        header = " | ".join(f"Tuần {i}: {total}" for i, total in enumerate(weeks, start=1))

    lines = [header]
    for first_day, last_day in periods:
        lines.append(period_line(prefix, first_day, last_day))
    return lines


if __name__ == "__main__":
    revenue = [42, 38, 51, 60, 75, 80, 47, 39, 55, 63, 70, 88, 91, 52, 44, 58]
    for line in report(revenue, [(8, 14), (4, 6), (15, 16), (3, 5), (1, 16), (5, 3), (10, 17), (0, 4)]):
        print(line)
    print(report([], [(1, 1)]))