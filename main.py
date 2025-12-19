from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True, slots=True)
class CoffeeOrder:
    base: str
    size: str
    milk: str = "none"
    syrups: Tuple[str, ...] = ()
    sugar: int = 0
    shots: int = 0 
    iced: bool = False
    price: float = 0.0
    description: str = ""

    def __str__(self) -> str:
        if self.description:
            return self.description
        return f"{self.size} {self.base} — {self.price:.2f}"


class CoffeeOrderBuilder:
    BASES: tuple[str, ...] = ("espresso", "americano", "latte", "cappuccino")
    SIZES: tuple[str, ...] = ("small", "medium", "large")
    MILKS: tuple[str, ...] = ("none", "whole", "skim", "oat", "soy")

    BASE_PRICES: dict[str, float] = {
        "espresso": 200.0,
        "americano": 250.0,
        "latte": 300.0,
        "cappuccino": 320.0,
    }

    SIZE_MULTIPLIERS: dict[str, float] = {
        "small": 1.0,
        "medium": 1.2,
        "large": 1.4,
    }

    MILK_SURCHARGES: dict[str, float] = {
        "none": 0.0,
        "whole": 30.0,
        "skim": 30.0,
        "oat": 60.0,
        "soy": 50.0,
    }

    SYRUP_PRICE: float = 40.0
    ICED_SURCHARGE: float = 0.2

    SHOT_PRICE: float = 80.0
    SHOTS_MIN: int = 0
    SHOTS_MAX: int = 3

    SUGAR_MIN: int = 0
    SUGAR_MAX: int = 5
    MAX_SYRUPS: int = 4

    # Инициализация билдера
    def __init__(self) -> None:
        self._base: Optional[str] = None
        self._size: Optional[str] = None
        self._milk: str = "none"
        self._syrups: list[str] = []
        self._sugar: int = 0
        self._shots: int = 0
        self._iced: bool = False

    # База напитка
    def set_base(self, base: str) -> CoffeeOrderBuilder:
        if base not in self.BASES:
            raise ValueError(f"Unknown base: {base!r}. Allowed: {self.BASES}")
        self._base = base
        return self

    # Размер напитка
    def set_size(self, size: str) -> CoffeeOrderBuilder:
        if size not in self.SIZES:
            raise ValueError(f"Unknown size: {size!r}. Allowed: {self.SIZES}")
        self._size = size
        return self

    # Вид молока
    def set_milk(self, milk: str) -> CoffeeOrderBuilder:
        if milk not in self.MILKS:
            raise ValueError(f"Unknown milk: {milk!r}. Allowed: {self.MILKS}")
        self._milk = milk
        return self

    # Добавление сиропа
    def add_syrup(self, name: str) -> CoffeeOrderBuilder:
        normalized = name.strip()
        if not normalized:
            raise ValueError("Syrup name must be non-empty")
        if normalized in self._syrups:
            return self
        if len(self._syrups) >= self.MAX_SYRUPS:
            raise ValueError(f"Too many syrups: max {self.MAX_SYRUPS}")
        self._syrups.append(normalized)
        return self

    # Количество сахара
    def set_sugar(self, teaspoons: int) -> CoffeeOrderBuilder:
        if not isinstance(teaspoons, int):
            raise TypeError("Sugar must be int (teaspoons)")
        if teaspoons < self.SUGAR_MIN or teaspoons > self.SUGAR_MAX:
            raise ValueError(
                f"Sugar out of range: {teaspoons}. Allowed: {self.SUGAR_MIN}..{self.SUGAR_MAX}"
            )
        self._sugar = teaspoons
        return self

    # Количество шотов
    def set_shots(self, shots: int) -> CoffeeOrderBuilder:
        if not isinstance(shots, int):
            raise TypeError("Shots must be int")
        if shots < self.SHOTS_MIN or shots > self.SHOTS_MAX:
            raise ValueError(
                f"Shots out of range: {shots}. Allowed: {self.SHOTS_MIN}..{self.SHOTS_MAX}"
            )
        self._shots = shots
        return self

    # Лед
    def set_iced(self, iced: bool = True) -> CoffeeOrderBuilder:
        if not isinstance(iced, bool):
            raise TypeError("iced must be bool")
        self._iced = iced
        return self

    # Сброс всех добавок 
    def clear_extras(self) -> CoffeeOrderBuilder:
        self._milk = "none"
        self._syrups = []
        self._sugar = 0
        self._shots = 0
        self._iced = False
        return self

    # Построение заказа
    def build(self) -> CoffeeOrder:
        if self._base is None:
            raise ValueError("base is required")
        if self._size is None:
            raise ValueError("size is required")

        base_price = self.BASE_PRICES[self._base]
        size_mul = self.SIZE_MULTIPLIERS[self._size]
        milk_fee = self.MILK_SURCHARGES[self._milk]
        syrup_fee = len(self._syrups) * self.SYRUP_PRICE
        shots_fee = self._shots * self.SHOT_PRICE
        iced_fee = self.ICED_SURCHARGE if self._iced else 0.0

        price = base_price * size_mul + milk_fee + syrup_fee + shots_fee + iced_fee
        price = round(float(price), 2)

        return CoffeeOrder(
            base=self._base,
            size=self._size,
            milk=self._milk,
            syrups=tuple(self._syrups),
            sugar=self._sugar,
            shots=self._shots,
            iced=self._iced,
            price=price,
            description=self._build_description(),
        )

    # Описание заказа
    def _build_description(self) -> str:
        assert self._base is not None and self._size is not None

        parts: list[str] = [f"{self._size} {self._base} />"]

        if self._milk != "none":
            parts.append(f"with {self._milk} milk")

        if self._syrups:
            syrups_str = ", ".join(self._syrups)
            parts.append(f" + {syrups_str}")

        if self._iced:
            parts.append("(iced)")

        if self._sugar != 0:
            parts.append(f"{self._sugar} tsp sugar")

        return " ".join(parts)



if __name__ == "__main__":
    b = CoffeeOrderBuilder()
    order = (
        b.set_base("latte")
        .set_size("medium")
        .set_milk("oat")
        .add_syrup("vanilla")
        .add_syrup("caramel")
        .set_sugar(2)
        .set_shots(1)
        .set_iced(True)
        .build()
    )

    assert isinstance(order, CoffeeOrder)
    assert isinstance(order.syrups, tuple)
    assert order.price > 0
    assert order.base == "latte"
    assert order.size == "medium"
    assert order.milk == "oat"
    assert order.sugar == 2
    assert order.shots == 1
    assert order.iced is True
    assert "vanilla" in order.syrups and "caramel" in order.syrups

    # Проверка описания
    assert order.description.startswith("medium latte /")
    assert "with oat milk" in order.description
    assert "+ vanilla, caramel" in order.description
    assert "(iced)" in order.description
    assert "2 tsp sugar" in order.description

    # Переиспользование билдера
    builder = CoffeeOrderBuilder().set_base("americano").set_size("small").set_sugar(1)
    order1 = builder.build()

    order2 = builder.set_size("large").set_iced(True).add_syrup("hazelnut").build()

    assert order1 is not order2
    assert order1.size == "small"
    assert order2.size == "large"
    assert order1.iced is False
    assert order2.iced is True
    assert order2.price > order1.price

    # Валидация обязательных полей
    try:
        CoffeeOrderBuilder().set_size("small").build()
        raise AssertionError("Expected ValueError for missing base")
    except ValueError:
        pass

    try:
        CoffeeOrderBuilder().set_base("espresso").build()
        raise AssertionError("Expected ValueError for missing size")
    except ValueError:
        pass

    # Нарушение лимитов
    try:
        CoffeeOrderBuilder().set_base("espresso").set_size("small").set_sugar(6)
        raise AssertionError("Expected ValueError for sugar limit")
    except ValueError:
        pass

    try:
        CoffeeOrderBuilder().set_base("espresso").set_size("small").set_shots(4)
        raise AssertionError("Expected ValueError for shots limit")
    except ValueError:
        pass

    # Дубликат сиропа 
    builder3 = CoffeeOrderBuilder().set_base("cappuccino").set_size("small")
    o1 = builder3.add_syrup("vanilla").build()
    o2 = builder3.add_syrup("vanilla").build()

    assert len(o1.syrups) == 1
    assert len(o2.syrups) == 1
    assert o1.price == o2.price

    # Лед доплату
    builder4 = CoffeeOrderBuilder().set_base("espresso").set_size("small")
    not_iced = builder4.build()
    iced = builder4.set_iced(True).build()
    assert iced.price > not_iced.price

    print("All asserts passed.")
