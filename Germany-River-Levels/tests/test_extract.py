import os

import pytest
import requests

from src import extract


class FakeResponse:
    def __init__(self, data, status_code=200):
        self.data = data
        self.status_code = status_code
        self.ok = status_code < 400

    def json(self):
        return self.data


def test_404_gives_empty_readings(monkeypatch):
    def fake_get(url, **kwargs):
        if "stations.json" in url:
            return FakeResponse([{"uuid": "magic-1", "longname": "MAGIC"}])
        return FakeResponse(None, status_code=404)

    monkeypatch.setattr(extract.requests, "get", fake_get)
    monkeypatch.setattr(extract.time, "sleep", lambda seconds: None)

    result = extract.extract_from_API("magic_river")

    assert result["stations"][0]["past_station_readings"] == []


@pytest.mark.skipif(not os.getenv("RUN_LIVE"), reason="set RUN_LIVE=1 to call the real API")
def test_how_many_stations_respond():
    base_url = "https://www.pegelonline.wsv.de/webservices/rest-api/v2"
    responding, total = 0, 0

    for water in extract.available_water_bodies_list():
        response = requests.get(f"{base_url}/stations.json",
                                params={"waters": water["shortname"]}, timeout=30)
        response.raise_for_status()

        for station in response.json():
            url = f"{base_url}/stations/{station['uuid']}/W/measurements.json?start=P1D"
            total += 1
            if requests.get(url, timeout=30).ok:
                responding += 1
            else:
                print(f"No response: {water['shortname']} / {station['longname']}")
            extract.time.sleep(0.2)     # good manners

    print(f"{responding} of {total} stations responded")
    assert responding > 0