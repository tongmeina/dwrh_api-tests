import os
import yaml
import yaml
from pathlib import Path
from typing import Any, Optional

def read_yaml(file_path):
    """读取yaml文件"""
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def write_yaml(self):
    with open(os.getcwd()+"./extract.yaml", mode="a+", encoding="utf-8") as file:
        value = yaml.dump(self, stream=file, allow_unicode=True)

def clear_yaml():
    with open(os.getcwd()+"./extract.yaml", mode="w") as file:
        file.truncate()
