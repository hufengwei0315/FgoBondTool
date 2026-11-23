import json
import os
import random
import time

import requests

# 这里是指定本地网络代理；如果代理地址不同，可以用环境变量覆盖
os.environ.setdefault("http_proxy", "http://127.0.0.1:7897")
os.environ.setdefault("https_proxy", "http://127.0.0.1:7897")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_PATH = os.path.join(BASE_DIR, "base")
MAX_RETRIES = 6
TIMEOUT = (10, 60)  # 连接超时 10 秒，读取超时 60 秒
REQUEST_INTERVAL = 2.0  # 每个文件成功下载后的间隔，避免连续请求压垮代理

# 复用同一个连接池，避免每个文件都重新和代理建立连接
SESSION = requests.Session()


def is_valid_json_file(path):
    """判断本地文件是否为可用的非空 JSON 数组。"""
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        return isinstance(data, list) and bool(data)
    except (OSError, ValueError):
        return False


def download_json(url, name):
    """下载并校验 JSON，成功后再原子替换目标文件。"""
    target_path = os.path.join(BASE_PATH, name)
    temp_path = target_path + ".part"
    last_error = None

    os.makedirs(BASE_PATH, exist_ok=True)

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"downloading Base File {name}（第 {attempt}/{MAX_RETRIES} 次）")
            response = SESSION.get(url, timeout=TIMEOUT)
            response.raise_for_status()

            if not response.content:
                raise ValueError("响应内容为空")

            data = response.json()
            if not isinstance(data, list) or not data:
                raise ValueError("JSON 内容不是非空数组")

            # 先写临时文件，确认完整后再替换，避免留下半截文件
            with open(temp_path, "wb") as file:
                file.write(response.content)
            os.replace(temp_path, target_path)

            print(f"下载完成 {name}：{len(data)} 条")
            return

        except (requests.RequestException, ValueError, OSError) as exc:
            last_error = exc
            print(f"下载失败 {name}：{exc}")

            if os.path.exists(temp_path):
                os.remove(temp_path)

            if attempt < MAX_RETRIES:
                wait_seconds = 2 ** attempt + random.uniform(0, 1)
                print(f"{wait_seconds:.1f} 秒后重试...")
                time.sleep(wait_seconds)

    # 更新失败时保留本地旧文件，让后续步骤仍能继续；旧文件会明确提示
    if os.path.exists(target_path) and is_valid_json_file(target_path):
        print(f"警告：{name} 下载失败，保留本地已有文件（可能不是最新版本）")
        return

    raise RuntimeError(f"{name} 下载失败，已重试 {MAX_RETRIES} 次：{last_error}")


def saveFile(fileUrlList, fileNameList):
    pairs = list(zip(fileUrlList, fileNameList))
    failed = []

    for index, (url, name) in enumerate(pairs):
        try:
            download_json(url, name)
        except RuntimeError as exc:
            failed.append(name)
            print(f"跳过 {name}，继续处理后续文件：{exc}")

        # 最后一个文件下载完后不需要再等待
        if index < len(pairs) - 1:
            print(f"{REQUEST_INTERVAL} 秒后继续下一个文件...")
            time.sleep(REQUEST_INTERVAL)

    if failed:
        raise RuntimeError("以下基础文件下载失败：" + "、".join(failed))


# 如果以后多了文件，就按照这个格式直接加一个文件 url 和 fileName
urls = ["https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/wiki.servants.1.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/wiki.servants.2.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/wiki.servants.3.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/wiki.servants.4.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/wiki.servants.5.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/servants.1.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/servants.2.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/servants.3.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/servants.4.json",
        "https://raw.githubusercontent.com/chaldea-center/chaldea-data/main/dist/servants.5.json"]
fileNames = ["wiki.servants.1.json",
             "wiki.servants.2.json",
             "wiki.servants.3.json",
             "wiki.servants.4.json",
             "wiki.servants.5.json",
             "servants.1.json",
             "servants.2.json",
             "servants.3.json",
             "servants.4.json",
             "servants.5.json"]

if __name__ == "__main__":
    try:
        saveFile(urls, fileNames)
    finally:
        SESSION.close()
