import json
from pathlib import Path
from wsgiref.util import setup_testing_defaults

import pytest

from jobfeed.api import create_app
from jobfeed.feed import fresher_feed, load


@pytest.fixture
def jobs():
    data_path = Path(__file__).resolve().parents[1] / "data" / "jobs.json"
    return load(data_path)


def get_jobs(app, query_string):
    environ = {}
    setup_testing_defaults(environ)
    environ.update(REQUEST_METHOD="GET", PATH_INFO="/jobs", QUERY_STRING=query_string)
    response = {}

    def start_response(status, headers):
        response.update(status=status, headers=dict(headers))

    body = b"".join(app(environ, start_response))
    assert response["status"] == "200 OK"
    assert response["headers"]["Content-Type"] == "application/json"
    return json.loads(body)


def test_jobs_with_city_and_no_query(jobs):
    expected = [job for job in fresher_feed(jobs) if job["city"] == "Pune"]
    assert any("analyst" not in job["title"].casefold() for job in expected)
    assert get_jobs(create_app(jobs), "city=Pune") == sorted(
        expected, key=lambda job: job["posted_on"], reverse=True
    )


def test_jobs_with_query_and_no_city(jobs):
    expected = [
        job for job in fresher_feed(jobs) if "analyst" in job["title"].casefold()
    ]
    assert any(job["city"] != "Pune" for job in expected)
    assert get_jobs(create_app(jobs), "q=analyst") == sorted(
        expected, key=lambda job: job["posted_on"], reverse=True
    )
