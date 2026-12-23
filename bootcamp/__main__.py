"""The course's three commands. Run them in the terminal:

    python -m bootcamp           check your connection (the first time, it asks for your settings)
    python -m bootcamp setup     save new settings: paste the line your instructor gave you
    python -m bootcamp update    get sessions that have been released since you last looked

The check finds your settings, makes one small call and tells you what it saw. It never prints your key.
"""
import os
import sys
from urllib.parse import urlsplit

import bootcamp


def later(found: dict) -> None:
    """Report on what later sessions need. Nothing here stops the check: each line only says what is ready.
    A copy of the course that does not hold those sessions yet is not told about them."""
    from bootcamp import _update
    released = (_update.release() or {}).get("sessions", 20)
    if released < 15:
        return
    try:
        bootcamp.embed(["ready"], cache=False)
        print(f"Embeddings    {bootcamp.embedding_deployment()} answers (needed from Session 15)")
    except Exception:
        print(f"Embeddings    no deployment named {bootcamp.embedding_deployment()} yet (needed from Session 15)")
    if released < 16:
        return
    if not found.get("AZURE_SEARCH_ENDPOINT"):
        print("Search        no search settings yet (needed from Session 16)")
        return
    try:
        from bootcamp import search
        name = search.index_name()
        print(f"Search        {urlsplit(found['AZURE_SEARCH_ENDPOINT']).netloc} answers. "
              f"The index {name} holds {search.count():,} records")
    except Exception as error:
        print(f"Search        NOT READY: {error}")


def setup() -> int:
    """Ask for the settings, save them, then check the connection with them."""
    from bootcamp import _setup
    print("Building AI Applications in the Cloud: your settings\n")
    if _setup.run(bootcamp.REQUIRED, bootcamp.REPO) != 0:
        return 1
    print()
    return check(ask=False)


def update() -> int:
    from bootcamp import _update
    print("Building AI Applications in the Cloud: update\n")
    done = _update.update()
    return 0 if done is not None else 1


def packages_missing() -> str | None:
    """A plain message when the course's packages are not installed here yet, or None when they are."""
    try:
        import dotenv  # noqa: F401
        import openai  # noqa: F401
        return None
    except ImportError:
        if os.environ.get("CODESPACES") == "true":
            return ("Your Codespace is still installing the course's packages. That happens once, in the first\n"
                    "few minutes. Wait until the terminal stops printing, then run this again.")
        return ("The course's packages are not installed in this Python.\n"
                "Run:  python3 install.py   (on Windows:  py install.py)")


def main(arguments: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if arguments is None else arguments
    problem = packages_missing()
    if problem:
        print(problem)
        return 1
    command = arguments[0].lower() if arguments else "check"
    if command == "setup":
        return setup()
    if command == "update":
        return update()
    if command == "check":
        return check()
    print(__doc__)
    return 1


def check(ask: bool = True) -> int:
    print("Building AI Applications in the Cloud: connection check\n")
    if os.environ.get("BOOTCAMP_OFFLINE") == "1":
        print("BOOTCAMP_OFFLINE=1 is set, so calls go to a stand-in, not to Azure.")
        print("Unset it to check the real connection.")
        return 1
    try:
        found = bootcamp.settings()
    except RuntimeError as error:
        if ask and sys.stdin.isatty():
            from bootcamp import _setup
            print("Settings      none yet. Let's add them.\n")
            if _setup.run(bootcamp.REQUIRED, bootcamp.REPO) != 0:
                return 1
            print()
            return check(ask=False)
        print(f"Settings      NOT READY\n\n{error}")
        return 1
    env_file = bootcamp.find_env_file()
    from_secrets = [name for name in bootcamp.REQUIRED if os.environ.get(name, "").strip()]
    source = "Codespaces secrets" if len(from_secrets) == len(bootcamp.REQUIRED) \
        else f"{env_file}" if not from_secrets else f"Codespaces secrets and {env_file}"
    print(f"Settings      all {len(bootcamp.REQUIRED)} found in: {source}")
    print(f"Endpoint      {urlsplit(bootcamp.base_url(found['AZURE_OPENAI_ENDPOINT'])).netloc}")
    print(f"Deployment    {found['AZURE_OPENAI_CHAT_DEPLOYMENT']}")
    host = urlsplit(bootcamp.base_url(found["AZURE_OPENAI_ENDPOINT"])).hostname or ""
    if not any(os.environ.get(name) for name in ("HTTPS_PROXY", "https_proxy")):
        import socket
        try:
            socket.getaddrinfo(host, 443)
        except OSError:
            print(f"Test call     FAILED\n\nThere is no server named {host}. The endpoint in your settings is wrong,\n"
                  "or it was cut short when it was copied. Run:  python -m bootcamp setup  and paste the whole line again.")
            return 1
    try:
        answer = bootcamp.ask("Reply with the single word: ready")
    except RuntimeError as error:
        print(f"Test call     FAILED\n\n{error}")
        return 1
    print(f"Test call     worked in {answer.seconds:.1f} seconds: {answer.text[:60]!r}")
    print(f"Model         {answer.model}")
    price_in, price_out = bootcamp.price_for(answer.model)
    print(f"Price used    ${price_in:.2f} in, ${price_out:.2f} out per million tokens")
    try:
        allowed = bootcamp.limits()
        if allowed["requests_per_minute"]:
            print(f"Limit         {allowed['requests_per_minute']} requests and "
                  f"{allowed['tokens_per_minute']:,} tokens a minute")
    except Exception:
        pass
    later(found)
    if not bootcamp.price_known(answer.model):
        print(f"\nNote: {answer.model} is not in PRICES in bootcamp/__init__.py, so costs are shown at the\n"
              f"{bootcamp.DEFAULT_PRICE} rates. Add a line for your model to get exact costs.")
    print("\nAll good. Open sessions/01/lesson.ipynb.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
