from core.weather_codes import condition_for


def test_clear_day():
    cond = condition_for(0)
    assert cond.label == "Clear sky"
    assert cond.group == "clear"


def test_partly_cloudy():
    assert condition_for(2).group == "partly_cloudy"


def test_rain_groups():
    assert condition_for(63).group == "rain"
    assert condition_for(80).group == "rain"


def test_snow():
    assert condition_for(75).group == "snow"


def test_thunder():
    assert condition_for(95).group == "thunder"


def test_unknown_code():
    cond = condition_for(999)
    assert cond.group == "cloudy"


def test_night_icons_swap_for_clear():
    assert condition_for(0).icon_night == "NIGHTS_STAY"
    assert condition_for(0).icon != condition_for(0).icon_night


def test_rain_icon_same_day_and_night():
    assert condition_for(63).icon == condition_for(63).icon_night
