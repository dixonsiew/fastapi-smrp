import oracledb

from fastapi_app.config import config

_dbrs_conn = None


def connect_dbrs():
    global _dbrs_conn
    username = config("report.db.username")
    pwd = config("report.db.pwd")
    url = config("report.db.url")
    host, port_sid = url.rsplit(":", 1)
    port, sid = port_sid.split("/")
    dsn = oracledb.makedsn(host, int(port), service_name=sid)
    _dbrs_conn = oracledb.connect(user=username, password=pwd, dsn=dsn)


def get_dbrs():
    global _dbrs_conn
    if _dbrs_conn is None:
        connect_dbrs()
    return _dbrs_conn


def close_dbrs():
    global _dbrs_conn
    if _dbrs_conn:
        _dbrs_conn.close()
