from abc import ABC, abstractmethod

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, name):
        if not self.validate_product_code(product_code):
            raise ValueError("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng chữ cái.")
        self.product_code = product_code
        self._name = name
        self.name = name 
        self.__stock_quantity = 0

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = str(value).strip().upper()

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    def _update_stock(self, amount):
        self.__stock_quantity += amount

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        match other:
            case BaseProduct():
                return self.stock_quantity + other.stock_quantity
            case _:
                return NotImplemented

    def __lt__(self, other):
        match other:
            case BaseProduct():
                return self.stock_quantity < other.stock_quantity
            case _:
                return NotImplemented

    @staticmethod
    def validate_product_code(product_code):
        return isinstance(product_code, str) and len(product_code) == 10 and product_code[0].isalpha()

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, name, required_temperature):
        super().__init__(product_code, name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        self._update_stock(quantity)

    def export_stock(self, quantity):
        loss = quantity * 0.05
        self._update_stock(-(quantity + loss))
        return loss

    def apply_cooling_cost(self):
        return self.stock_quantity * 3000


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, name, max_safety_limit):
        super().__init__(product_code, name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
        self._update_stock(quantity)

    def export_stock(self, quantity):
        self._update_stock(-quantity)
        return 0


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, name, required_temperature, max_safety_limit):
        BaseProduct.__init__(self, product_code, name)
        self.required_temperature = required_temperature
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        HazardousProduct.import_stock(self, quantity)

    def export_stock(self, quantity):
        return ColdStorageProduct.export_stock(self, quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        product.export_stock(quantity)
        return "FedEx"


class DHLCarrier:
    def ship_package(self, product, quantity):
        product.export_stock(quantity)
        return "DHL"


def dispatch_to_carrier(carrier_agent, product, quantity):
    if not hasattr(carrier_agent, 'ship_package'):
        raise AttributeError("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật")
    return carrier_agent.ship_package(product, quantity)


def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh")
        print("6. Điều phối vận chuyển qua Đối tác")
        print("7. Thoát chương trình")
        print("==========================================")
        
        choice = input("Chọn chức năng (1-7): ")

        match choice:
            case '1':
                print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
                print("1. Cold Storage Product (Hàng Đông Lạnh)")
                print("2. Hazardous Product (Hàng Nguy Hiểm)")
                print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
                prod_type = input("Chọn loại sản phẩm (1-3): ")
                
                code = input("Nhập mã sản phẩm 10 ký tự: ")
                name = input("Nhập tên sản phẩm: ")
                
                try:
                    match prod_type:
                        case '1':
                            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                            new_prod = ColdStorageProduct(code, name, temp)
                            print("\nĐăng ký sản phẩm Đông Lạnh thành công!")
                        case '2':
                            limit = int(input("Nhập hạn mức an toàn tối đa: "))
                            new_prod = HazardousProduct(code, name, limit)
                            print("\nĐăng ký sản phẩm Nguy Hiểm thành công!")
                        case '3':
                            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                            limit = int(input("Nhập hạn mức an toàn tối đa: "))
                            new_prod = HybridPremiumProduct(code, name, temp, limit)
                            print("\nĐăng ký sản phẩm Lai Cao Cấp thành công!")
                        case _:
                            print("Lựa chọn không hợp lệ.")
                            continue
                    
                    products.append(new_prod)
                    current_product = new_prod
                    print(f"Tên sản phẩm: {current_product.name}")
                    
                except ValueError as e:
                    print(f"Lỗi: {e}")

            case '2':
                if not current_product:
                    print("Hệ thống chưa có thông tin sản phẩm. Vui lòng đăng ký ở Chức năng 1.")
                    continue
                    
                print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
                print(f"Loại sản phẩm: {current_product.__class__.__name__}")
                print(f"Chuỗi kho: {current_product.warehouse_name}")
                print(f"Mã sản phẩm: {current_product.product_code}")
                print(f"Tên sản phẩm: {current_product.name}")
                print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
                
                if hasattr(current_product, 'required_temperature'):
                    print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                if hasattr(current_product, 'max_safety_limit'):
                    print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
                    
                print(f"MRO: {[cls.__name__ for cls in current_product.__class__.mro()]}")

            case '3':
                if not current_product:
                    print("Vui lòng đăng ký hoặc chọn sản phẩm trước.")
                    continue
                    
                print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
                print("1. Nhập kho")
                print("2. Xuất kho")
                action = input("Chọn giao dịch (1-2): ")
                
                try:
                    match action:
                        case '1':
                            amount = int(input("Nhập số lượng nhập kho: "))
                            current_product.import_stock(amount)
                            print(f"Nhập kho thành công! Tồn kho mới: {current_product.stock_quantity} đơn vị")
                        case '2':
                            amount = int(input("Nhập số lượng cần xuất: "))
                            loss = current_product.export_stock(amount)
                            print("Xuất kho thành công!")
                            print(f"Số lượng yêu cầu: {amount} đơn vị")
                            if loss > 0:
                                print(f"Số lượng hao hụt bảo quản (5%): {loss} đơn vị")
                            print(f"Tổng số lượng khấu trừ trong kho: {amount + loss} đơn vị")
                        case _:
                            print("Lựa chọn giao dịch không hợp lệ.")
                except ValueError as e:
                    print(e)

            case '4':
                if not current_product:
                    print("Vui lòng đăng ký hoặc chọn sản phẩm trước.")
                    continue
                    
                if hasattr(current_product, 'apply_cooling_cost'):
                    print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
                    print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
                    print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                    cost = current_product.apply_cooling_cost()
                    print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")
                else:
                    print("Sản phẩm này không yêu cầu tính phí làm lạnh phụ trội.")

            case '5':
                if len(products) < 2:
                    print("Cần ít nhất 2 sản phẩm trong hệ thống để thực hiện so sánh.")
                    continue
                    
                print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO ---")
                print(f"Sản phẩm hiện tại (A): {current_product.name} (Tồn kho: {current_product.stock_quantity} đơn vị)")
                
                for i, prod in enumerate(products):
                    if prod != current_product:
                        print(f"{i}. {prod.product_code} ({prod.name} - Tồn kho: {prod.stock_quantity} đơn vị)")
                        
                idx = int(input("Chọn ID sản phẩm đối ứng (B) từ danh sách: "))
                other_product = products[idx]
                
                is_less = current_product < other_product
                total_stock = current_product + other_product
                
                compare_text = "ÍT HƠN" if is_less else "KHÔNG ÍT HƠN"
                print(f"[Kết quả So sánh]: Tồn kho sản phẩm A {compare_text} tồn kho sản phẩm B.")
                print(f"[Kết quả Tổng hợp]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total_stock} đơn vị.")

            case '6':
                if not current_product:
                    print("Vui lòng đăng ký hoặc chọn sản phẩm trước.")
                    continue
                    
                print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
                print("1. Vận chuyển qua đối tác FedEx")
                print("2. Vận chuyển qua đối tác DHL")
                gw_choice = input("Chọn đối tác vận chuyển (1-2): ")
                
                match gw_choice:
                    case '1':
                        carrier = FedExCarrier()
                        c_name = "FedEx"
                    case '2':
                        carrier = DHLCarrier()
                        c_name = "DHL"
                    case _:
                        print("Lựa chọn đối tác không hợp lệ.")
                        continue
                
                amount = int(input("Nhập số lượng hàng hóa bàn giao: "))
                print(f"[Hệ thống {c_name}]: Đang tiếp nhận mã sản phẩm {current_product.product_code}...")
                
                try:
                    dispatch_to_carrier(carrier, current_product, amount)
                    print("Xác thực đối tác bằng Duck Typing thành công!")
                    print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {amount} đơn vị.")
                    print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị.")
                except Exception as e:
                    print(f"Lỗi vận chuyển: {e}")

            case '7':
                print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
                break
                
            case _:
                print("Chức năng không hợp lệ, vui lòng chọn lại.")

if __name__ == "__main__":
    main()