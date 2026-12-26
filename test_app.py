import importlib
import app as app_module


def test_home_route_uses_temporary_data_dir(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))

    importlib.reload(app_module)

    client = app_module.app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Hello from Python" in response.data
    assert b"Visits: 1" in response.data

    assert (tmp_path / "visits.txt").read_text() == "1"
