"""Local JSON API for the job feed."""

import json
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from .feed import load, search


def create_app(jobs):
    def app(environ, start_response):
        headers = [("Content-Type", "application/json")]
        if environ["PATH_INFO"] != "/jobs":
            start_response("404 Not Found", headers)
            return [b'{"error":"Not found"}']
        if environ["REQUEST_METHOD"] != "GET":
            start_response("405 Method Not Allowed", headers + [("Allow", "GET")])
            return [b'{"error":"Method not allowed"}']

        params = parse_qs(environ["QUERY_STRING"])
        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]
        body = json.dumps(search(jobs, city=city, role_contains=role)).encode("utf-8")
        start_response("200 OK", headers)
        return [body]

    return app


if __name__ == "__main__":
    data_path = Path(__file__).resolve().parents[1] / "data" / "jobs.json"
    with make_server("127.0.0.1", 8000, create_app(load(data_path))) as server:
        server.serve_forever()
