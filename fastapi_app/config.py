import os
from dotenv import dotenv_values

cf = dotenv_values(".env")

def config(key: str) -> str:
    return cf.get(key, "")