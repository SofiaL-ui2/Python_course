#!/usr/bin/env python
"""Запуск команд управления проектом Django."""

import os
import sys


def main():
    """Передать аргументы командной строки обработчику Django."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blogicum.settings')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
