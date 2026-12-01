import sys
from pathlib import Path


def check_850(order_text):
    """Check one purchase order and return its messages and transaction support status."""
    messages = []
    opening_control = ""
    closing_control = ""
    actual_count = 0
    declared_count = ""
    inside_transaction = False
    po_number = ""

    for segment in order_text.split("~"):
        elements = segment.strip().split("*")
        segment_id = elements[0]

        if segment_id == "ST":
            transaction_type = elements[1] if len(elements) > 1 else ""
            if transaction_type != "850":
                found = transaction_type or "a missing transaction type"
                messages.append(f"FAIL: Expected an 850 purchase order. Found {found}.")
                return messages, False

            inside_transaction = True
            if len(elements) > 2:
                opening_control = elements[2]

        # Count before closing the transaction so SE itself is included.
        if inside_transaction and segment_id:
            actual_count += 1

        if segment_id == "SE":
            inside_transaction = False
            if len(elements) > 1:
                declared_count = elements[1]
            if len(elements) > 2:
                closing_control = elements[2]

        elif segment_id == "BEG":
            if len(elements) > 3:
                po_number = elements[3].strip()
            if po_number:
                messages.append(f"PO number: {po_number}")
            if len(elements) > 5:
                messages.append(f"PO date: {elements[5]}")

        elif segment_id == "PO1":
            if len(elements) < 8:
                messages.append(
                    "FAIL: A PO1 line ends before the expected item ID. Check the order line."
                )
                continue

            line_number = elements[1]
            quantity = elements[2]
            unit = elements[3]
            unit_price = elements[4]
            item_id = elements[7]
            messages.append(
                f"Line {line_number}: {item_id} | {quantity} {unit} at {unit_price} each"
            )

    if not opening_control or not closing_control:
        messages.append("FAIL: A control number is missing.")
    elif opening_control == closing_control:
        messages.append(f"PASS: Both control numbers are {opening_control}.")
    else:
        messages.append(
            f"FAIL: The order opens with {opening_control} and closes with {closing_control}."
        )

    if not declared_count.isdecimal():
        messages.append("FAIL: The SE segment count is missing or is not a number.")
    elif int(declared_count) == actual_count:
        messages.append(f"PASS: The order declares and contains {actual_count} segments.")
    else:
        messages.append(
            f"FAIL: The order declares {declared_count} segments but contains {actual_count}."
        )

    if po_number:
        messages.append(f"PASS: The purchase order number is {po_number}.")
    else:
        messages.append("FAIL: The purchase order number is missing from BEG03.")

    return messages, True


if __name__ == "__main__":
    sample_name = sys.argv[1] if len(sys.argv) > 1 else "850_valid.edi"
    sample_path = Path(__file__).parent / "samples" / sample_name
    order_text = sample_path.read_text(encoding="utf-8")

    messages, finished_checks = check_850(order_text)
    for message in messages:
        print(message)

    if not finished_checks:
        sys.exit(1)