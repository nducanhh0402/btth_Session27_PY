# 1. Trừu tượng & Đóng gói (ABC & Encapsulation)
# Cốt lõi: Lớp cha BaseAccount đóng vai trò như một "bản thiết kế" nghiêm ngặt. Việc dùng @abstractmethod bắt buộc các tài khoản con phải tự định nghĩa hàm rút/nạp tiền riêng.
# Bảo mật: Số dư __balance được giấu kín (private). Bên ngoài chỉ có thể xem qua @property balance chứ không thể tự ý sửa đổi, tránh gian lận dữ liệu.
# 2. Đa kế thừa & Cơ chế MRO (Method Resolution Order)
# Cốt lõi: HybridAccount là đứa con lai thừa hưởng tính năng tính lãi từ SavingsAccount và hoàn tiền từ DigitalPremiumMixin.
# Thứ tự ưu tiên: Python quét tìm phương thức theo quy tắc từ trái qua phải, từ dưới lên trên: HybridAccount -> SavingsAccount -> BaseAccount -> DigitalPremiumMixin. Cơ chế này giúp gọi đúng hàm super() mà không làm xung đột hệ thống.
# 3. Đa hình và Đằng sau Duck Typing
# Cốt lõi: Hàm thanh toán process_payment hoàn toàn không quan tâm bạn truyền vào cổng VNPay, ViettelMoney hay bất kỳ cổng nào khác trong tương lai.
# Triết lý: "Cứ có hàm execute_pay là chạy". Nhờ vậy, sau này ngân hàng muốn thêm 100 cổng thanh toán mới thì chỉ cần viết thêm class mới, tuyệt đối không phải sửa lại code cũ.
# 4. Nạp chồng toán tử (Operator Overloading)
# Cốt lõi: Bình thường Python không thể hiểu Tài_khoản_A + Tài_khoản_B hay Tài_khoản_A < Tài_khoản_B.
# Giải pháp: Bằng cách "dạy" cho hệ thống thông qua __add__ và __lt__, bạn có thể so sánh và gộp số dư trực tiếp giữa các đối tượng một cách mượt mà và tự nhiên nhất.




from abc import ABC, abstractmethod


class BaseAccount(ABC):
    """Abstract base class for all account types.

    This class defines the common structure and behaviors expected from every
    account in the Vietcombank Digibank simulator.
    """

    bank_name = "Vietcombank"

    def __init__(self, account_number: str, owner_name: str, initial_balance: float = 0.0):
        # Private attribute to encapsulate the account balance.
        self.__balance = float(initial_balance)
        self._account_number = account_number
        self.owner_name = owner_name

        if not self.validate_account_number(account_number):
            raise ValueError("Invalid account number. Must be exactly 10 digits.")

    @property
    def account_number(self) -> str:
        return self._account_number

    @property
    def owner_name(self) -> str:
        return self.__name

    @owner_name.setter
    def owner_name(self, value: str) -> None:
        # Normalize owner name: strip extra spaces and uppercase.
        normalized = " ".join(value.strip().split()).upper()
        self.__name = normalized

    @property
    def balance(self) -> float:
        """Read-only balance property. No direct setter is exposed."""
        return self.__balance

    def _update_balance(self, amount: float) -> None:
        self.__balance = amount

    @abstractmethod
    def deposit(self, amount: float) -> float:
        """Deposit money into the account.

        Subclasses must override this method with their business rules.
        """
        pass

    @abstractmethod
    def withdraw(self, amount: float) -> float:
        """Withdraw money from the account.

        Subclasses must override this method with their withdrawal rules.
        """
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        """Validate that the account number is exactly 10 digits."""
        return isinstance(account_number, str) and account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str) -> None:
        """Update the shared bank name for all account classes."""
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    """Savings account with interest accrual and early withdrawal fee."""

    def __init__(self, account_number: str, owner_name: str, interest_rate: float, initial_balance: float = 0.0):
        super().__init__(account_number, owner_name, initial_balance)
        self.interest_rate = interest_rate

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        new_balance = self.balance + amount
        self._update_balance(new_balance)
        return new_balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        fee = amount * 0.02
        total_deduction = amount + fee
        if total_deduction > self.balance:
            raise ValueError("Insufficient funds for savings withdrawal including early withdrawal fee.")
        new_balance = self.balance - total_deduction
        self._update_balance(new_balance)
        return fee

    def apply_interest(self) -> float:
        interest = self.balance * self.interest_rate
        self._update_balance(self.balance + interest)
        return interest


class CreditAccount(BaseAccount):
    """Credit account that allows negative balance inside a credit limit."""

    def __init__(self, account_number: str, owner_name: str, credit_limit: float, initial_balance: float = 0.0):
        super().__init__(account_number, owner_name, initial_balance)
        self.credit_limit = credit_limit

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        new_balance = self.balance + amount
        self._update_balance(new_balance)
        return new_balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        prospective_balance = self.balance - amount
        if prospective_balance < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép")
        self._update_balance(prospective_balance)
        return prospective_balance


class DigitalPremiumMixin:
    """Mixin providing premium digital rewards, independent from BaseAccount."""

    def cashback_reward(self, amount: float) -> float:
        if amount > 5_000_000:
            cashback = amount * 0.01
            return cashback
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    """Hybrid account combining savings interest and premium cashback features."""

    def deposit(self, amount: float) -> float:
        new_balance = super().deposit(amount)
        cashback = self.cashback_reward(amount)
        if cashback > 0:
            self._update_balance(self.balance + cashback)
        return cashback


class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> None:
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")


class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> None:
        print(f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}...")


def process_payment(payment_gateway, account: BaseAccount, amount: float) -> None:
    try:
        payment_gateway.execute_pay(account, amount)
    except AttributeError:
        raise AttributeError("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
    account.withdraw(amount)


def format_currency(amount: float) -> str:
    return f"{amount:,.0f} VND"


def ask_float(prompt: str) -> float:
    while True:
        try:
            raw = input(prompt).replace(',', '').strip()
            value = float(raw)
            return value
        except ValueError:
            print("Giá trị không hợp lệ. Vui lòng nhập số.")


def ask_choice(prompt: str, choices: tuple) -> str:
    while True:
        choice = input(prompt).strip()
        if choice in choices:
            return choice
        print(f"Lựa chọn không hợp lệ. Vui lòng chọn trong {choices}.")


def choose_account(accounts: list[BaseAccount], exclude: BaseAccount | None = None) -> BaseAccount | None:
    available = [acc for acc in accounts if acc is not exclude]
    if not available:
        return None
    for idx, acc in enumerate(available, 1):
        acc_type = type(acc).__name__
        print(f"{idx}. {acc.account_number} - {acc.owner_name} ({acc_type}) - {format_currency(acc.balance)}")
    selection = ask_choice("Chọn tài khoản (theo số): ", tuple(str(i) for i in range(1, len(available) + 1)))
    return available[int(selection) - 1]


def main() -> None:
    accounts: list[BaseAccount] = []
    current_account: BaseAccount | None = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            account_type = ask_choice("Chọn loại tài khoản (1-3): ", ("1", "2", "3"))
            account_number = input("Nhập số tài khoản 10 chữ số: ").strip()
            if not BaseAccount.validate_account_number(account_number):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue
            if any(acc.account_number == account_number for acc in accounts):
                print("Số tài khoản đã tồn tại. Vui lòng sử dụng số khác.")
                continue
            owner_name = input("Nhập tên chủ tài khoản: ").strip()

            try:
                if account_type == "1":
                    interest_rate = ask_float("Nhập lãi suất năm (ví dụ 0.05): ")
                    current_account = SavingsAccount(account_number, owner_name, interest_rate)
                    accounts.append(current_account)
                    print("\nMở tài khoản Tiết kiệm thành công!")
                elif account_type == "2":
                    credit_limit = ask_float("Nhập hạn mức tín dụng (ví dụ 20000000): ")
                    current_account = CreditAccount(account_number, owner_name, credit_limit)
                    accounts.append(current_account)
                    print("\nMở tài khoản Tín dụng thành công!")
                else:
                    interest_rate = ask_float("Nhập lãi suất năm (ví dụ 0.05): ")
                    current_account = HybridAccount(account_number, owner_name, interest_rate)
                    accounts.append(current_account)
                    print("\nMở tài khoản Hybrid thành công!")
                print(f"Chủ tài khoản: {current_account.owner_name}")
            except ValueError as error:
                print(f"Lỗi khi mở tài khoản: {error}")

        elif choice == "2":
            if current_account is None:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            print("--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {type(current_account).__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.owner_name}")
            print(f"Số dư: {format_currency(current_account.balance)}")
            if isinstance(current_account, SavingsAccount):
                print(f"Lãi suất: {current_account.interest_rate * 100:.1f}% / năm")
            if isinstance(current_account, HybridAccount):
                print(f"Giao thừa tự động: {current_account.interest_rate * 100:.1f}% / năm")
            if isinstance(current_account, CreditAccount):
                print(f"Hạn mức tín dụng: {format_currency(current_account.credit_limit)}")
            print("MRO:", " -> ".join(cls.__name__ for cls in type(current_account).mro()))

        elif choice == "3":
            if current_account is None:
                print("Hệ thống chưa có tài khoản đang hoạt động. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            print("--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            action = ask_choice("Chọn giao dịch (1-2): ", ("1", "2"))
            amount = ask_float("Nhập số tiền: ")
            try:
                if action == "1":
                    cashback = current_account.deposit(amount)
                    if cashback and isinstance(current_account, HybridAccount):
                        print("Nạp tiền thành công!")
                        print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({format_currency(cashback)}) vào tài khoản!")
                        print(f"Số dư mới: {format_currency(current_account.balance)}")
                    else:
                        print("Nạp tiền thành công!")
                        print(f"Số dư mới: {format_currency(current_account.balance)}")
                else:
                    if isinstance(current_account, SavingsAccount) and not isinstance(current_account, HybridAccount):
                        fee = current_account.withdraw(amount)
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {format_currency(amount)}")
                        print(f"Phí phạt rút trước hạn (2%): {format_currency(fee)}")
                        print(f"Số dư còn lại: {format_currency(current_account.balance)}")
                    else:
                        new_balance = current_account.withdraw(amount)
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {format_currency(amount)}")
                        if isinstance(current_account, CreditAccount):
                            print("(Sử dụng hạn mức thấu chi)" if new_balance < 0 else "")
                            print(f"Số dư hiện tại: {format_currency(current_account.balance)}")
                        else:
                            print(f"Số dư còn lại: {format_currency(current_account.balance)}")
            except ValueError as error:
                print(f"Giao dịch không thành công: {error}")

        elif choice == "4":
            if current_account is None:
                print("Hệ thống chưa có tài khoản đang hoạt động. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            print("--- TÍNH LÃI ĐỊNH KỲ ---")
            if isinstance(current_account, SavingsAccount):
                old_balance = current_account.balance
                interest = current_account.apply_interest()
                print(f"Số dư trước tính lãi: {format_currency(old_balance)}")
                print(f"Lãi suất năm: {current_account.interest_rate * 100:.1f}%")
                print(f"Tiền lãi nhận được: +{format_currency(interest)}")
                print(f"Số dư mới sau khi cộng lãi: {format_currency(current_account.balance)}")
            else:
                print("Tính năng không hỗ trợ cho tài khoản tín dụng.")

        elif choice == "5":
            if current_account is None or len(accounts) < 2:
                print("Cần ít nhất 2 tài khoản trong hệ thống để thực hiện chức năng này.")
                continue
            print("--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {current_account.owner_name} (Số dư: {format_currency(current_account.balance)})")
            other = choose_account(accounts, exclude=current_account)
            if other is None:
                print("Không có tài khoản khác để so sánh.")
                continue
            comparison = "NHỎ HƠN" if current_account < other else "KHÔNG NHỎ HƠN"
            total = current_account + other
            print(f"Tài khoản đối ứng (B): {other.account_number} ({other.owner_name} - Số dư: {format_currency(other.balance)})")
            print(f"[Kết quả So sánh (__lt__)]: Số dư tài khoản A {comparison} số dư tài khoản B.")
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {format_currency(total)}.")

        elif choice == "6":
            if current_account is None:
                print("Hệ thống chưa có tài khoản đang hoạt động. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            print("--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            gateway_choice = ask_choice("Chọn cổng thanh toán (1-2): ", ("1", "2"))
            amount = ask_float("Nhập số tiền hóa đơn: ")
            gateway = VNPayGateway() if gateway_choice == "1" else ViettelMoneyGateway()
            try:
                process_payment(gateway, current_account, amount)
                print("Xác thực thanh toán bằng Duck Typing thành công!")
                print(f"Tài khoản đã thanh toán hóa đơn giá trị: {format_currency(amount)}.")
                print(f"Số dư mới: {format_currency(current_account.balance)}.")
            except AttributeError as error:
                print(error)
            except ValueError as error:
                print(f"Thanh toán không thành công: {error}")

        elif choice == "7":
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Chức năng không hợp lệ. Vui lòng chọn lại.")


if __name__ == "__main__":
    main()
