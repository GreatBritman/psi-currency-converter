from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def convert(amount, source, target, table):
    """Перевести сумму через лей без промежуточного округления."""
    if source == target:
        return amount
    return amount * table.per_unit(source) / table.per_unit(target)


def format_amount(value):
    """Две цифры после запятой, для малых значений четыре значащие."""
    if value != 0 and abs(value) < CENT:
        return f"{Decimal(f'{value:.3e}'):f}".rstrip("0")
    return f"{value.quantize(CENT, ROUND_HALF_UP):,}".replace(",", " ")


def format_rate(value):
    text = f"{Decimal(f'{value:.5e}'):f}"
    return text.rstrip("0").rstrip(".") if "." in text else text
