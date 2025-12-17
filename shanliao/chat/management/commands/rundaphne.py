from django.core.management.base import BaseCommand
import subprocess
import sys
import os


class Command(BaseCommand):
    help = 'Run Daphne ASGI server with configurable options'

    def add_arguments(self, parser):
        parser.add_argument(
            '--host',
            default='0.0.0.0',
            help='Host to bind to (default: 0.0.0.0)'
        )
        parser.add_argument(
            '--port',
            default='8000',
            help='Port to listen on (default: 8000)'
        )
        # 移除了 --verbosity 参数，使用基类自带的

    def handle(self, *args, **options):
        host = options['host']
        port = options['port']
        verbosity = options['verbosity']  # 使用基类提供的 verbosity

        # 构建 Daphne 命令
        daphne_command = [
            sys.executable, "-m", "daphne",
            "shanliao.asgi:application",
            "-b", host,
            "-p", port,
        ]

        # 根据详细级别添加不同的日志级别
        if verbosity >= 2:
            daphne_command.extend(["-v", "2"])
        elif verbosity == 0:
            daphne_command.extend(["-v", "0"])
        else:
            daphne_command.extend(["-v", "1"])

        if verbosity >= 1:
            self.stdout.write(
                self.style.SUCCESS(f'Starting Daphne server on {host}:{port}')
            )
            self.stdout.write(f'Running command: {" ".join(daphne_command)}')

        try:
            # 使用当前环境变量运行，确保 Django 设置正确
            subprocess.run(daphne_command, check=True)
        except subprocess.CalledProcessError as e:
            self.stderr.write(self.style.ERROR(f'Daphne server failed: {e}'))
            sys.exit(1)
        except KeyboardInterrupt:
            if verbosity >= 1:
                self.stdout.write(self.style.WARNING('\nServer stopped by user'))