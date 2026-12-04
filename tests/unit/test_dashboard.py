from streamlit.testing.v1 import AppTest


def test_nine_sections_and_empty_auth_state():
    app = AppTest.from_file("dashboard/app.py", default_timeout=15).run()
    assert not app.exception
    from dashboard.workbench import TABS

    assert [t.label for t in app.tabs] == TABS
    assert len(TABS) == 9
    assert len(app.info) > 0
