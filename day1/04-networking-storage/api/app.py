import os
import socket

import psycopg
import redis
from flask import Flask, jsonify

app = Flask(__name__)
cache = redis.Redis(host=os.environ.get("REDIS_HOST", "cache"), port=6379)
DATABASE_URL = os.environ["DATABASE_URL"]


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")


@app.get("/")
def index():
    hits = cache.incr("hits")
    with psycopg.connect(DATABASE_URL) as conn:
        pg_version = conn.execute("select version()").fetchone()[0]
    return jsonify(
        served_by=socket.gethostname(),
        hits=hits,
        postgres=pg_version.split(",")[0],
    )
