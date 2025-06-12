#!/usr/bin/env python3
import os

def virtualka() -> str | None:
    try:
        venv_path = os.environ.get('VIRTUAL_ENV')
        print(f"Сделано: {venv_path}")
    except Exception as e:
        print(f'Не сделано: {e}')
        raise


if __name__ == '__main__':
    virtualka()

