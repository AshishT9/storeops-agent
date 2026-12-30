from src.security.redaction import redact


def test_masks_contact_and_card_details_only():
    text = redact("card 4111 1111 1111 1111, me@x.co.in, +91 98765 43210, order A100, Rs 2400")
    assert text == "card [card], [email], [phone], order A100, Rs 2400"
