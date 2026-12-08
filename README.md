# Kiosk Support Archive

A technician can bundle the kiosk log and allowed settings for repair. The synthetic archive contains logs/kiosk.log and config/display.ini and excludes both a private file and a link to it.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. The build interpreter needs setuptools 68 or newer.

Start in the checkout root in Bash. Install a wheel into a temporary environment and run the demo from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
python "$PROJECT/tests/test_cli.py"
```

## Engineering decision

Archiving a directory recursively can include unapproved files and filesystem links. The command opens each allowed member through directory descriptors, refuses symbolic links, and writes a regular TAR member using a fixed relative name.

See the [implementation](src/kiosk_support_archive.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
