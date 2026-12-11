"""Собирает vendor/openskp/openskp.mjs — библиотеку OpenSKP (чтение/запись SketchUp .skp) одним ESM-файлом.

    python scripts/build_openskp.py          (нужны Node.js и npm; build.py эту сборку НЕ запускает — файл лежит в репозитории)

openskp@1.8.0 (MIT) тянет earcut, fflate, flatbuffers: esbuild вкладывает их внутрь, «голых» импортов не остаётся,
так что файл грузится и в окне, и в фоновом потоке. Пакеты ставятся во временную папку, в репозиторий не кладутся.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "vendor", "openskp")
VERSION = "1.8.0"


def run(cmd, cwd):
    subprocess.run(cmd, cwd=cwd, check=True, shell=(os.name == "nt"))


def main():
    work = tempfile.mkdtemp(prefix="openskp_build_")
    try:
        with open(os.path.join(work, "package.json"), "w", encoding="utf-8") as f:
            f.write('{"name":"b","private":true}')
        run(["npm", "install", "--no-audit", "--no-fund", f"openskp@{VERSION}", "esbuild"], work)
        entry = os.path.join(work, "node_modules", "openskp", "dist", "index.mjs")
        os.makedirs(OUT, exist_ok=True)
        run(["npx", "esbuild", entry, "--bundle", "--format=esm", "--platform=browser", "--target=es2022", "--minify",
             "--legal-comments=none", "--outfile=" + os.path.join(OUT, "openskp.mjs")], work)
        shutil.copyfile(os.path.join(work, "node_modules", "openskp", "LICENSE"), os.path.join(OUT, "LICENSE"))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    size = os.path.getsize(os.path.join(OUT, "openskp.mjs"))
    print(f"vendor/openskp/openskp.mjs: {size / 1024:.0f} КБ (openskp {VERSION})")


if __name__ == "__main__":
    sys.exit(main())
