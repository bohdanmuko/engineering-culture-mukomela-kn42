from app.archive import SAMPLE_EVERY, WINDOW_SECONDS, RecentWindow


def test_average_is_returned_on_every_third_call() -> None:
    window = RecentWindow()

    assert window.observe(2) is None
    assert window.observe(4) is None
    assert window.observe(6) == 3.0


def test_refresh_on_a_sampling_call_does_not_divide_by_zero() -> None:
    window = RecentWindow()
    window.observe(2)
    window.observe(4)
    # Вікно оновлюється саме на виклику, який має віддати середнє: даних ще немає.
    window._started -= WINDOW_SECONDS

    assert window.observe(6) is None


def test_window_keeps_working_after_refresh() -> None:
    window = RecentWindow()
    window._started -= WINDOW_SECONDS

    results = [window.observe(5) for _ in range(3 * SAMPLE_EVERY)]

    assert results == [None, None, 5.0] * SAMPLE_EVERY
