def select_immediate(
    operation: str,
    destination: str,
    source: str,
    value: int,
) -> str | None:
    if operation == "sub":
        value = value * -1
    if not (-32768 <= value <= 32767):
        return None
    if operation == "add":
        return f"addi {destination}, {source}, {value}"
    elif operation == "sub":
        return f"addi {destination}, {source}, {value}"
    return None


def optimize_array_addressing(index: int) -> int | None:
    if not (-32768 <= index * 4 <= 32767):
        return None
    return index * 4
