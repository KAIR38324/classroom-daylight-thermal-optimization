"""Restore the three unmodified zzuthesis dependencies for this edition.

Fetches only missing files from one upstream commit. To stay offline, use
--from-dir with a local checkout of that commit, or --check to verify only.
"""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

COMMIT = "7565f04df6ee5c935021b2d91582c60b5a2d5064"
UPSTREAM = "tuxify/zzuthesis"
PROJECT = Path(__file__).resolve().parent / "论文工程"
FILES = {
    "zzuthesis.cls": "71231bae5f744dae899cb63e7c0bda0e15e9d13d09d980b2fcfc8c562094e5b3",
    "docutils.sty": "845476f84512464ebad973787806f79d0ba122515f10ac642d2cc8fecd95ab24",
    "zzubib.bst": "cac6287934aed8c6faa19a8491cadb0488601ace3450677f6d6f4220520f459f",
}


def verify(name, data):
    if sha256(data).hexdigest() != FILES[name]:
        raise ValueError(f"{name} 校验失败，文件内容与固定提交不符。")
    return data


def fetch(name):
    targets = [
        f"https://raw.githubusercontent.com/{UPSTREAM}/{COMMIT}/{name}",
        f"https://api.github.com/repos/{UPSTREAM}/contents/{name}?ref={COMMIT}",
    ]
    failures = []
    for i, url in enumerate(targets):
        try:
            req = Request(url, headers={"User-Agent": "zzuthesis-template-restore"})
            with urlopen(req, timeout=25) as response:
                data = response.read(500_000)
            if i:
                data = b64decode(json.loads(data)["content"])
            return verify(name, data)
        except (OSError, URLError, KeyError, ValueError) as exc:
            failures.append(str(exc))
    raise RuntimeError(f"{name} 获取失败。可使用 --from-dir 指定上游文件所在目录。{failures}")


def main():
    p = ArgumentParser(description=__doc__)
    opts = p.add_mutually_exclusive_group()
    opts.add_argument("--check", action="store_true", help="仅核实本机文件，不联网")
    opts.add_argument("--from-dir", type=Path, help="从指定的模板目录读取，适合离线安装")
    args = p.parse_args()
    if not PROJECT.is_dir() or PROJECT.resolve().parent != Path(__file__).resolve().parent:
        raise ValueError("请保持论文工程目录与脚本的相对位置。")
    missing = []
    for name in FILES:
        path = PROJECT / name
        if path.is_symlink() or path.resolve().parent != PROJECT.resolve():
            raise ValueError(f"文件路径异常 {name}")
        if path.exists():
            verify(name, path.read_bytes())
        else:
            missing.append(name)
    if missing and args.check:
        raise FileNotFoundError("缺少模板文件 " + ", ".join(missing))
    verified = {name: verify(name, (args.from_dir / name).read_bytes())
                if args.from_dir else fetch(name) for name in missing}
    for name, data in verified.items():
        with (PROJECT / name).open("xb") as dest:
            dest.write(data)
    for name in FILES:
        verify(name, (PROJECT / name).read_bytes())
        print(f"OK  {name}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from exc
