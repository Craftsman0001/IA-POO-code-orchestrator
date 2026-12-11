import os
import importlib.util
import pytest


def load_order_manager_class():
    # Dynamically loads the generated Python file specified by the
    # `CODE_TO_TEST` environment variable (set by analyzer.py before running pytest).
    file_path = os.getenv("CODE_TO_TEST", "outputs/code_v0.py")
    spec = importlib.util.spec_from_file_location("generated_module", file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load generated code from {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.OrderManager


# Base pricing and customer discount tests
# Test $100 gross with a standard customer and express shipping.
# The current QC tax is 14.975%, so the total is $129.975.
def test_standard_customer_express_shipping():
    OrderManager = load_order_manager_class()
    manager = OrderManager()
    assert manager.calculate_total(
        100.0, "standard", "express"
    ) == pytest.approx(129.975)


# Test the 10% premium discount and its increase to 15% at $200.
# The first calculation uses QC tax; the second uses US tax.
def test_premium_customer():
    OrderManager = load_order_manager_class()
    manager = OrderManager()

    assert manager.calculate_total(100.0, "premium", "standard") == pytest.approx(
        103.4775
    )
    assert manager.calculate_total(200.0, "premium", "standard", region="US") == pytest.approx(
        181.9
    )


# Test the 15% enterprise discount and its increase to 20% at $500.
# Enterprise customers also get pickup_point delivery for free.
def test_enterprise_customer():
    OrderManager = load_order_manager_class()
    manager = OrderManager()

    assert manager.calculate_total(
        100.0, "enterprise", "pickup_point"
    ) == pytest.approx(97.72875)
    assert manager.calculate_total(
        500.0, "enterprise", "pickup_point", region="US"
    ) == pytest.approx(428.0)


# Regional taxes are applied after customer and promo discounts, before shipping.
# Check each tax rate on a $100 standard order with free standard delivery.
@pytest.mark.parametrize(
    ("region", "expected_total"),
    [("QC", 114.975), ("ON", 113.0), ("US", 107.0), ("EU", 120.0)],
)
def test_regional_taxes(region, expected_total):
    OrderManager = load_order_manager_class()
    manager = OrderManager()
    assert manager.calculate_total(
        100.0, "standard", "standard", region=region
    ) == pytest.approx(expected_total)


# Test the $10 WELCOME10 discount and its $50 minimum subtotal.
# A premium subtotal of $49.50 must raise ValueError.
def test_welcome_promo_and_minimum_subtotal():
    OrderManager = load_order_manager_class()
    manager = OrderManager()
    assert manager.calculate_total(
        60.0, "standard", "standard", promo_code="WELCOME10", region="US"
    ) == pytest.approx(53.5)

    # Reject the promo when the customer discount leaves less than $50.
    with pytest.raises(ValueError):
        manager.calculate_total(
            55.0, "premium", "standard", promo_code="WELCOME10"
        )


# Test the 20% SAVE20 discount and its maximum discount of $50.
# The $100 case checks the percentage; the $500 case checks the cap.
def test_save20_discount_is_capped_at_50_dollars():
    OrderManager = load_order_manager_class()
    manager = OrderManager()
    assert manager.calculate_total(
        100.0, "standard", "standard", promo_code="SAVE20", region="US"
    ) == pytest.approx(85.6)
    assert manager.calculate_total(
        500.0, "standard", "standard", promo_code="SAVE20", region="US"
    ) == pytest.approx(481.5)


# Test standard shipping at $5 below $50 and free at $50 or more.
# US tax gives totals of $47.80 at $40 and $53.50 at $50.
def test_standard_shipping_50_threshold():
    OrderManager = load_order_manager_class()
    manager = OrderManager()
    assert manager.calculate_total(
        40.0, "standard", "standard", region="US"
    ) == pytest.approx(47.8)
    assert manager.calculate_total(
        50.0, "standard", "standard", region="US"
    ) == pytest.approx(53.5)


# Test the express fee change at $150 and pickup_point fees.
# Pickup costs $3 for standard customers and is free for enterprise customers.
def test_express_shipping_threshold_and_enterprise_pickup():
    OrderManager = load_order_manager_class()
    manager = OrderManager()

    below_threshold = manager.calculate_total(
        100.0, "standard", "express", region="US"
    )
    at_threshold = manager.calculate_total(
        150.0, "standard", "express", region="US"
    )
    assert below_threshold == pytest.approx(122.0)
    assert at_threshold == pytest.approx(168.5)
    standard_total = manager.calculate_total(
        100.0, "standard", "standard", region="US"
    )
    pickup_total = manager.calculate_total(
        100.0, "standard", "pickup_point", region="US"
    )
    assert pickup_total - standard_total == pytest.approx(3.0)
    assert manager.calculate_total(
        100.0, "enterprise", "pickup_point", region="US"
    ) == pytest.approx(
        manager.calculate_total(100.0, "enterprise", "standard", region="US")
    )


# Reject unknown customer types, promo codes, regions, and shipping modes.
def test_unknown_order_options_raise_value_error():
    OrderManager = load_order_manager_class()
    manager = OrderManager()

    with pytest.raises(ValueError):
        manager.calculate_total(100.0, "guest", "standard")
    with pytest.raises(ValueError):
        manager.calculate_total(100.0, "standard", "standard", promo_code="BAD")
    with pytest.raises(ValueError):
        manager.calculate_total(100.0, "standard", "standard", region="XX")
    with pytest.raises(ValueError):
        manager.calculate_total(100.0, "standard", "drone")


# Check the exact payment confirmation and the card, PayPal, and transfer fees.
# A $122 order ends at $125.05 by card and $125.96 by PayPal.
def test_process_payment():
    OrderManager = load_order_manager_class()
    manager = OrderManager()

    assert manager.process_payment(
        100.0, "standard", "express", "card", region="US"
    ) == "Payment of $125.05 confirmed via card (Region: US)"
    assert manager.process_payment(
        100.0, "standard", "express", "paypal", region="US"
    ) == "Payment of $125.96 confirmed via paypal (Region: US)"
    assert manager.process_payment(
        100.0, "standard", "standard", "bank_transfer", region="US"
    ) == "Payment of $107.00 confirmed via bank_transfer (Region: US)"


# Reject bank transfers below $100 and payment methods not in the specification.
def test_bank_transfer_minimum_and_unknown_payment_method():
    OrderManager = load_order_manager_class()
    manager = OrderManager()

    with pytest.raises(ValueError):
        manager.process_payment(
            50.0, "standard", "standard", "bank_transfer", region="US"
        )
    with pytest.raises(ValueError):
        manager.process_payment(100.0, "standard", "standard", "cash")


# Check that a successful payment is recorded with its rounded final amount.
# This PayPal transaction must be stored as $110.51.
def test_successful_payments_are_saved_in_order_history():
    OrderManager = load_order_manager_class()
    manager = OrderManager()
    manager.process_payment(
        100.0, "standard", "standard", "paypal", region="US"
    )

    assert manager.get_order_history() == [
        {
            "customer_type": "standard",
            "region": "US",
            "payment_method": "paypal",
            "final_amount": 110.51,
        }
    ]