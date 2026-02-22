import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from garminconnect import Garmin

DEFAULT_TOKEN_DIR = Path("~/.garminconnect").expanduser()


def create_client(token_dir: Path = DEFAULT_TOKEN_DIR) -> Garmin:
    load_dotenv()

    garth_token = os.environ.get("GARTH_TOKEN")
    if garth_token:
        client = Garmin()
        client.login(garth_token)
        return client

    email = os.environ.get("GARMIN_EMAIL")
    password = os.environ.get("GARMIN_PASSWORD")

    client = Garmin(email=email, password=password)

    token_path = str(token_dir)
    if token_dir.exists():
        client.login(token_path)
    elif email and password:
        client.login()
        client.garth.dump(token_path)
    else:
        print(
            "No authentication found.\n"
            "Set GARTH_TOKEN in .env (from `uvx garth login`),\n"
            "or set GARMIN_EMAIL and GARMIN_PASSWORD in .env",
            file=sys.stderr,
        )
        sys.exit(1)

    return client
