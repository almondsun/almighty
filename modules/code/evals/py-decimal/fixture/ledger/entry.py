from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Entry:
    day: date
    description: str
    amount: float  # positive = income, negative = expense
