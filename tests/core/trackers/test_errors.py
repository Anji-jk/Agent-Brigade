from core.trackers.errors import NO_DESCRIPTION, EditRefused, TrackerError


def test_a_refused_edit_is_a_tracker_error_with_a_message_to_show():
    assert issubclass(EditRefused, TrackerError)
    assert str(EditRefused("the text to find is empty.")) == "the text to find is empty."


def test_no_description_says_to_ask_the_user():
    assert NO_DESCRIPTION == "it has no description to edit. Ask the user."
