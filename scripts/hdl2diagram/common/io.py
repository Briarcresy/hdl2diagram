import json


def read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def create_file(path, content):
    # 仅创建新文件，避免与 RTL、输入 JSON 或已编辑的图纸重名。
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(content)
