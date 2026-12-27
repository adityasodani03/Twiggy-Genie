from apps.commerce_api.services.restaurant_service import (
    calculate_distance,
    calculate_eta
)


def test_distance_calculation():

    distance = calculate_distance(
        12.9716, 77.5946,
        12.9352, 77.6245
    )

    assert 4 < distance < 5


def test_eta_calculation():

    eta = calculate_eta(10, 20)

    assert eta == 54
