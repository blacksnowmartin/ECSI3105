from dataclasses import dataclass, field
from datetime import date


@dataclass
class WaterSystem:
    tank_capacity_liters: float
    current_liters: float
    daily_usage_liters: float
    low_water_threshold_days: float = 5.0

    def __post_init__(self) -> None:
        if self.tank_capacity_liters <= 0:
            raise ValueError("Tank capacity must be positive.")
        if not (0 <= self.current_liters <= self.tank_capacity_liters):
            raise ValueError("Current liters must be between 0 and tank capacity.")
        if self.daily_usage_liters < 0:
            raise ValueError("Daily usage cannot be negative.")

    @property
    def days_remaining(self) -> float:
        if self.daily_usage_liters <= 0:
            return float("inf")
        return self.current_liters / self.daily_usage_liters

    @property
    def is_low(self) -> bool:
        return self.days_remaining < self.low_water_threshold_days

    def add_water(self, liters: float, source: str = "rain/vendor") -> str:
        if liters < 0:
            raise ValueError("Cannot add negative liters.")
        added = min(liters, self.tank_capacity_liters - self.current_liters)
        self.current_liters += added
        return (
            f"[WATER] +{added:.0f}L ({source}) -> "
            f"{self.current_liters:.0f}L / {self.tank_capacity_liters:.0f}L"
        )

    def log_daily_use(self, liters: float | None = None) -> str:
        used = self.daily_usage_liters if liters is None else liters
        if used < 0:
            raise ValueError("Water used cannot be negative.")
        self.current_liters = max(0.0, self.current_liters - used)
        alert = "LOW - ration or order water!" if self.is_low else "OK"
        return (
            f"[WATER] -{used:.0f}L -> {self.current_liters:.0f}L left "
            f"(~{self.days_remaining:.1f} days) [{alert}]"
        )


@dataclass(frozen=True)
class Expense:
    category: str
    note: str
    amount_kes: float
    recorded_on: date = field(default_factory=date.today)


@dataclass
class PantryItem:
    name: str
    current_kg: float
    min_kg: float = 5.0

    @property
    def needs_restock(self) -> bool:
        return self.current_kg <= self.min_kg


@dataclass
class HouseholdManager:
    homestead_name: str
    water: WaterSystem
    monthly_budget_kes: float
    expenses: list[Expense] = field(default_factory=list)
    pantry: dict[str, PantryItem] = field(default_factory=dict)
    _total_spent: float = field(init=False, default=0.0)

    def __post_init__(self) -> None:
        self._total_spent = sum(e.amount_kes for e in self.expenses)
        # Normalize keys to lowercase for reliable lookups
        self.pantry = {k.lower(): v for k, v in self.pantry.items()}

    @property
    def total_spent(self) -> float:
        return self._total_spent

    @property
    def remaining_budget(self) -> float:
        return self.monthly_budget_kes - self._total_spent

    def log_expense(self, category: str, note: str, amount_kes: float) -> str:
        if amount_kes < 0:
            raise ValueError("Expense amount cannot be negative.")
        expense = Expense(category=category, note=note, amount_kes=amount_kes)
        self.expenses.append(expense)
        self._total_spent += amount_kes
        return (
            f"[BUDGET] {category}: KES {amount_kes:,.0f} ({note}) | "
            f"Spent: KES {self._total_spent:,.0f} | Left: KES {self.remaining_budget:,.0f}"
        )

    def use_pantry(self, item_name: str, kg_used: float) -> str:
        if kg_used < 0:
            raise ValueError("Used quantity cannot be negative.")
        key = item_name.lower()
        if key not in self.pantry:
            return f"[PANTRY] '{item_name}' not tracked."

        item = self.pantry[key]
        item.current_kg = max(0.0, item.current_kg - kg_used)
        alert = "RESTOCK NEEDED!" if item.needs_restock else "OK"
        return f"[PANTRY] {item.name}: {item.current_kg:.1f}kg left (min {item.min_kg:.1f}kg) [{alert}]"

    def restock_pantry(self, item_name: str, kg_added: float, min_kg: float | None = None) -> str:
        if kg_added < 0:
            raise ValueError("Restock quantity cannot be negative.")
        key = item_name.lower()
        if key in self.pantry:
            item = self.pantry[key]
            item.current_kg += kg_added
            if min_kg is not None:
                item.min_kg = min_kg
        else:
            item = PantryItem(
                name=item_name,
                current_kg=kg_added,
                min_kg=5.0 if min_kg is None else min_kg,
            )
            self.pantry[key] = item

        return f"[PANTRY] Restocked +{kg_added:.1f}kg {item.name} -> {item.current_kg:.1f}kg"

    def daily_summary(self) -> str:
        low_items = [item.name for item in self.pantry.values() if item.needs_restock]
        return "\n".join([
            f"\n=== {self.homestead_name} ({date.today()}) ===",
            f"Water: {self.water.current_liters:.0f}L / {self.water.tank_capacity_liters:.0f}L "
            f"(~{self.water.days_remaining:.1f} days)",
            f"Budget: KES {self.total_spent:,.0f} used of KES {self.monthly_budget_kes:,.0f}",
            f"Low Pantry Items: {', '.join(low_items) if low_items else 'None'}",
        ])


if __name__ == "__main__":
    tank = WaterSystem(tank_capacity_liters=10000, current_liters=2400, daily_usage_liters=350)
    home = HouseholdManager(
        homestead_name="Kikumbulyu Homestead",
        water=tank,
        monthly_budget_kes=25000,
        pantry={
            "maize": PantryItem("Maize", 45.0, 20.0),
            "beans": PantryItem("Beans", 12.0, 8.0),
            "flour": PantryItem("Flour", 4.0, 5.0),
        },
    )

    print(home.water.log_daily_use())
    print(home.water.add_water(3000, source="roof rain catchment"))
    print(home.log_expense("Energy", "Solar battery check & paraffin", 1800))
    print(home.log_expense("Food", "Market vegetables & cooking oil", 1250))
    print(home.use_pantry("flour", 1.5))
    print(home.daily_summary())
