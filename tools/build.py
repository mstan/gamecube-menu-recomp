# SPDX-License-Identifier: MIT
"""Build the Windows launcher, HLE runtime and private BIOS module."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "gcnllr"
sys.path.insert(0, str(ENGINE / "tools"))


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def prepare_recompcore(work):
    lock = ENGINE / "third_party/bluewake/config/dependencies.lock.json"
    pin = next(item for item in json.loads(lock.read_text())["dependencies"] if item["id"] == "recompcore")
    target = work / "dependencies/recompcore"
    if not target.exists():
        target.mkdir(parents=True)
        subprocess.run(["git", "-C", target, "init"], check=True)
        subprocess.run(["git", "-C", target, "fetch", "--depth", "1", pin["url"], pin["sha"]], check=True)
        subprocess.run(["git", "-C", target, "checkout", "--detach", "FETCH_HEAD"], check=True)
    if git("-C", target, "rev-parse", "HEAD") != pin["sha"]:
        raise ValueError(f"RecompCore differs from the engine's lock in {target}")


def build_launcher(work, jobs):
    from aurora_build import compiler_environment

    env = compiler_environment(work)
    cmake = shutil.which("cmake", path=env["PATH"])
    directory = work / "launcher"
    subprocess.run([cmake, "-S", ROOT, "-B", directory, "-G", "Ninja",
                    "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_CXX_COMPILER=clang-cl",
                    "-DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded"], env=env, check=True)
    subprocess.run([cmake, "--build", directory, "--parallel", str(jobs)], env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-root", type=Path, required=True)
    parser.add_argument("--firmware-native", type=Path, help="Verified original complete firmware generation")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--target", choices=("all", "launcher", "host", "firmware"), default="all")
    args = parser.parse_args()
    work = args.work_root.resolve()
    if work.is_relative_to(ROOT) or args.jobs < 1:
        parser.error("Use a work directory outside the source tree and positive --jobs")
    if args.target != "launcher" and not args.firmware_native:
        parser.error("The HLE host and module require --firmware-native")
    if not (ENGINE / "tools/recompcore_build.py").is_file():
        parser.error("Initialize the gcnllr submodule with git submodule update --init --recursive")
    work.mkdir(parents=True, exist_ok=True)
    if args.target in ("all", "launcher"):
        build_launcher(work, args.jobs)
    if args.target == "launcher":
        return
    prepare_recompcore(work)
    shared = ["--work-root", work, "--firmware-native", args.firmware_native.resolve(), "--jobs", str(args.jobs)]
    if args.target in ("all", "host"):
        subprocess.run([sys.executable, "-B", ENGINE / "tools/recompcore_build.py", *shared,
                        "--sdk", "hle", "--dsp", "hle", "--firmware-cpu", "module",
                        "--firmware-services", "module-native", "--firmware-blocks", "behaviour",
                        "--firmware-access", "spans", "--memory-cache", "visible",
                        "--service-stack", "native-memory", "--gx-worker", "synchronous",
                        "--gx-copies", "gpu-owned", "--gx-frame-packets", "--gx-one-copy",
                        "--persistent-geometry"], check=True)
    if args.target in ("all", "firmware"):
        subprocess.run([sys.executable, "-B", ENGINE / "tools/bios_module_build.py", *shared,
                        "--blocks", "behaviour", "--native-gx-inline", "--local-services",
                        "--out", work / "bios-module-src", "--build-directory", work / "bios-module"],
                       check=True)


if __name__ == "__main__":
    main()
