"""Allow invocation via `python -m distill_forge`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
