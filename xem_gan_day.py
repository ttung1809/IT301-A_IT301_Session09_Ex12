"""Mục "Sản phẩm đã xem gần đây" trên ứng dụng Tiki, dùng deque có giới hạn."""


from collections import deque
from itertools import islice


class RecentlyViewed:
    """Giữ tối đa limit sản phẩm đã xem gần nhất, mới nhất trước; xem lại sản phẩm đã có thì đưa nó lên đầu."""

    def __init__(self, limit):
        self._check_limit(limit)
        self._items = deque(maxlen=limit)          # mới nhất ở bên trái

    @staticmethod
    def _check_limit(limit):
        """Giới hạn phải là số nguyên dương (bool cũng bị từ chối vì type(True) is bool)."""
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")

    def view(self, product):
        """Ghi nhận khách vừa xem product (mã đã bỏ khoảng trắng hai đầu và đổi sang chữ in hoa)."""
        code = product.strip().upper()
        if not code:                                # mã rỗng: bỏ qua, không đụng tới danh sách
            return

        # Xem lại sản phẩm đã có: bỏ bản cũ rồi đưa lên đầu để không bị trùng.
        # Kiểm tra và remove đều O(N) phép so sánh, nhưng N = limit nhỏ;
        # appendleft là O(1) và không phải dịch các phần tử như list.insert(0, ...).
        if code in self._items:
            self._items.remove(code)
        self._items.appendleft(code)

    def items(self):
        """List mã sản phẩm, mới nhất trước."""
        return list(self._items)                    # O(N), chỉ dùng để hiển thị

    def set_limit(self, limit):
        """Đổi giới hạn; giới hạn nhỏ hơn thì chỉ giữ các sản phẩm mới nhất."""
        self._check_limit(limit)
        # maxlen không sửa được sau khi tạo deque, nên tạo deque mới.
        # islice lấy tối đa limit phần tử đầu tiên (mới nhất); O(N) khi phải sao chép.
        self._items = deque(islice(self._items, limit), maxlen=limit)

    def clear(self):
        """Xóa toàn bộ lịch sử xem."""
        self._items.clear()


if __name__ == "__main__":
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        history.view(product)
        print(f"Xem {product!r:9} -> {history.items()}")
    history.set_limit(2)
    print("Giới hạn 2:", history.items())
    history.set_limit(5)
    history.view("SP09")
    print("Giới hạn 5, xem SP09:", history.items())
