"""Run from the repository root using the production Make targets."""

import argparse
from contextlib import contextmanager
from getpass import getpass
from ipaddress import IPv4Address
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

SSH_HOST = os.getenv("PORTFOLIO_SSH", "portfolio-prod")
SSH = ["ssh", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10"]
POSTGRES = "portfolio-prod-postgres-1"
PORT = 15432
CONTENT = Path("../portfolio-content").resolve()


def setup():
    """Provision the role on the existing volume. psql handles password input."""
    psql = "psql -X -v ON_ERROR_STOP=1 -U portfolio_admin -d portfolio"
    with Path(__file__).with_name("importer.sql").open("rb") as sql:
        subprocess.run(
            [*SSH, "-T", SSH_HOST, f"sudo -n docker exec -i {POSTGRES} {psql}"],
            stdin=sql, check=True,
        )
    print("Choose a unique importer password. Save it in your password manager.", flush=True)
    subprocess.run(
        [*SSH, "-t", SSH_HOST,
         f"sudo -n docker exec -it {POSTGRES} {psql} -c '\\password portfolio_importer'"],
        check=True,
    )


@contextmanager
def tunnel():
    # Docker assigns a new IP when a container is recreated. Resolve it on each run.
    template = '{{(index .NetworkSettings.Networks "portfolio-prod_database").IPAddress}}'
    inspect = f"sudo -n docker inspect -f '{template}' {POSTGRES}"
    address = IPv4Address(subprocess.check_output(
        [*SSH, "-T", SSH_HOST, inspect], text=True
    ).strip())
    with TemporaryDirectory(prefix="pf-", dir="/tmp") as directory:
        socket = f"{directory}/ssh"
        master = [*SSH, "-S", socket]
        try:
            subprocess.run([
                *master, "-M", "-fNT", "-o", "ControlPersist=no",
                "-o", "ExitOnForwardFailure=yes", "-o", "ServerAliveInterval=15",
                "-o", "ServerAliveCountMax=3",
                "-L", f"127.0.0.1:{PORT}:{address}:5432", SSH_HOST,
            ], check=True)
            yield
        finally:
            if Path(socket).exists():
                subprocess.run([*master, "-O", "exit", SSH_HOST], check=True)


def publish(mode):
    if not (CONTENT / "collections.yaml").is_file():
        raise SystemExit(f"Missing {CONTENT}/collections.yaml")
    if CONTENT == Path("examples/content").resolve():
        raise SystemExit("Refusing to publish the example directory.")
    print(f"Production {mode}: {CONTENT} -> {SSH_HOST}/portfolio", flush=True)
    if mode == "apply" and input("Type APPLY to publish: ") != "APPLY":
        raise SystemExit("Cancelled.")
    password = getpass("PostgreSQL password for portfolio_importer: ")
    if not password:
        raise SystemExit("Password required.")
    os.environ.update(
        POSTGRES_HOST="127.0.0.1", POSTGRES_PORT=str(PORT), POSTGRES_DB="portfolio",
        POSTGRES_USER="portfolio_importer", POSTGRES_PASSWORD=password,
        PGCONNECT_TIMEOUT="10",
    )
    with tunnel():
        from portfolio_backend.database import engine
        from portfolio_backend.content import cli

        try:
            # Detect connection and login failures before uploading any images.
            with engine.connect() as connection:
                identity = connection.exec_driver_sql(
                    "SELECT current_database(), current_user, "
                    "has_table_privilege(current_user, 'public.projects', 'INSERT')"
                ).one()
                if tuple(identity) != ("portfolio", "portfolio_importer", True):
                    raise SystemExit("Unexpected database, user or permissions.")
            sys.argv = ["content", "--content-dir", str(CONTENT), f"--{mode}"]
            cli.main()
        finally:
            engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["setup", "preview", "apply"])
    mode = parser.parse_args().mode
    if not sys.stdin.isatty():
        raise SystemExit("Use an interactive terminal.")
    if mode == "setup":
        setup()
    else:
        publish(mode)
