from core.trackers.errors import EditRefused, TrackerError


def test_a_refused_edit_is_a_tracker_error_with_a_message_to_show():
    assert issubclass(EditRefused, TrackerError)
    assert str(EditRefused("the text to find is empty.")) == "the text to find is empty."
