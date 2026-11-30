#!/usr/bin/env python3
import argparse
import re
import tomllib

import yaml


def python_to_js(python_package: str, replacements: dict[str, str]) -> str | None:
    return replacements.get(python_package) or python_package.replace("-", "_")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("packages", nargs="+")
    parser.add_argument("--replace", action="append")

    args = parser.parse_args()

    replacements = dict([a.split(":", 1) for a in args.replace])
    packages = set(args.packages)
    checked = set()

    uv_commit_re = re.compile(r"#([0-9a-f]+)$")
    pnpm_commit_re = re.compile(r"tar\.gz\/([0-9a-f]+)")

    with (
        open("uv.lock", "rb") as uv_lock_fd,
        open(file="pnpm-lock.yaml", mode="r") as pnpm_lock_fd,
    ):
        pnpm_docs = yaml.load_all(pnpm_lock_fd, yaml.SafeLoader)

        pnpm_lock = list(pnpm_docs)[-1]

        npm_packages = pnpm_lock["importers"]["."]["dependencies"]

        uv_lock = tomllib.load(uv_lock_fd)

        for python_module in uv_lock["package"]:
            python_module_name = python_module["name"]

            if python_module_name not in packages:
                continue

            npm_package_name = python_to_js(python_module_name, replacements)

            if not npm_package_name:
                continue

            print("checking", python_module_name)

            python_version = uv_commit_re.search(python_module["source"]["git"])
            assert python_version
            python_version = python_version.group(1)

            npm_version = pnpm_commit_re.search(
                npm_packages[npm_package_name]["version"]
            )
            assert npm_version
            npm_version = npm_version.group(1)

            assert npm_version == python_version, (
                f"{python_module_name} versions differ in uv.lock and pnpm-lock.yaml ({python_version[:8]} vs. {npm_version[:8]}). Run `make dependencies` to fix this."
            )

            checked.add(python_module_name)

    assert checked == packages, "Some asserted packages do not exist."


if __name__ == "__main__":
    main()
