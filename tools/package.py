# SPDX-License-Identifier: MIT
"""Package the launcher and verified Windows HLE runtime."""

import argparse
import json
from pathlib import Path
import sys
import zipfile

from build import ENGINE, ROOT, git
from shared_workflow import workflow

sys.path.insert(0, str(ENGINE / "tools"))
from common import digest


def package(work, archive):
    host = json.loads((work / "recompcore-system/native-build.json").read_text())
    settings = host["configuration"]
    expected = {"sdk": "hle", "dsp": "hle", "firmware_cpu": "module",
                "firmware_services": "module-native", "firmware_blocks": "behaviour",
                "title_cpu": "chassis", "function_native_sources": None}
    if any(settings[key] != value for key, value in expected.items()) or host["apploader"]:
        raise ValueError("The firmware-only HLE runtime is required")
    for name, sha in host["machine_sources"].items():
        if digest(ENGINE / name) != sha:
            raise ValueError(f"Runtime source differs from the engine checkout: {name}")
    if git("-C", ENGINE, "rev-parse", "HEAD") != git("-C", ROOT, "rev-parse", "HEAD:gcnllr"):
        raise ValueError("The engine checkout differs from the committed submodule pin")

    closure = workflow.artifact_closure(work / "recompcore-system/native-build.json")
    executable = Path(closure["executable"]["path"])
    dlls = ("gcnllr-native-gx.dll", "SDL3.dll", "webgpu_dawn.dll", "libpng16.dll",
            "zlib1.dll", "dxil.dll", "dxcompiler.dll")
    if sorted(dlls) != sorted(host["runtime_libraries"]):
        raise ValueError("Unexpected runtime dependency closure")
    launcher = work / "launcher/GameCube Menu.exe"
    files = {"GameCube Menu.exe": launcher}
    for name, sha in {executable.name: host["sha256"], **host["runtime_libraries"]}.items():
        path = executable.parent / name
        files[f"runtime/{name}"] = path
    identity = {
        "source": git("-C", ROOT, "rev-parse", "HEAD"),
        "gcnllr": git("-C", ENGINE, "rev-parse", "HEAD"),
        "bluewake": host["bluewake"],
        "recompcore": host["recompcore"],
        "gc_wii_core": git("-C", ENGINE / "third_party/lle/runtime", "rev-parse", "HEAD"),
        "gc_dsp_core": git("-C", ENGINE / "third_party/lle/runtime/dsp_lle", "rev-parse", "HEAD"),
        "ipl_sha256": host["firmware"]["identity"]["ipl"],
        "package_files": {name: digest(path) for name, path in files.items()},
    }

    dependencies = work / "native/app/_deps"
    recompcore = work / "dependencies/recompcore"
    notices = {
        "gcnllr-LICENSE": ENGINE / "LICENSE",
        "BlueWake-LICENSE": ENGINE / "third_party/bluewake/LICENSE",
        "RecompCore-COPYING": recompcore / "COPYING",
        "Aurora-LICENSE": recompcore / "GXRuntime/graphics/aurora/LICENSE",
        "gc-wii-core-LICENSE": ENGINE / "third_party/lle/runtime/LICENSE",
        "gc-wii-core-THIRD-PARTY": ENGINE / "third_party/lle/THIRD_PARTY_NOTICES.md",
        "gc-dsp-core-LICENSE": ENGINE / "third_party/lle/runtime/dsp_lle/LICENSE",
        "SDL3-LICENSE": dependencies / "sdl3_prebuilt-src/licenses/SDL3/LICENSE.txt",
        "libpng-LICENSE": dependencies / "png-src/LICENSE",
        "zlib-ng-LICENSE": dependencies / "zlib-src/LICENSE.md",
        "Abseil-LICENSE": dependencies / "abseil-cpp-src/LICENSE",
        "fmt-LICENSE": dependencies / "fmt-src/LICENSE",
        "Dear-ImGui-LICENSE": dependencies / "imgui-src/LICENSE.txt",
        "xxHash-LICENSE": dependencies / "xxhash-src/LICENSE",
        "zstd-LICENSE": dependencies / "zstd-src/LICENSE",
        "Tracy-LICENSE": dependencies / "tracy-src/LICENSE",
        "FreeType-LICENSE": dependencies / "freetype-src/LICENSE.TXT",
    }
    notices.update({path.name: path for path in (ROOT / "licenses").iterdir() if path.is_file()})
    files.update({f"licenses/{name}": path for name, path in notices.items()})
    files.update({name: ROOT / name for name in ("README.md", "LICENSE", "product.json")})
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=5) as output:
        for name, path in files.items():
            output.write(path, name)
        output.writestr("build.json", json.dumps(identity, indent=2) + "\n")
    with zipfile.ZipFile(archive) as output:
        if output.testzip() is not None:
            raise ValueError("Archive integrity check failed")
    print(f"{digest(archive)}  {archive}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    package(args.work_root.resolve(), args.out.resolve())


if __name__ == "__main__":
    main()
