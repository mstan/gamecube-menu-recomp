# SPDX-License-Identifier: MIT
"""The Menu owns the real provider attachment contract; the engine owns CMake."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
ENGINE=ROOT/'gcnllr'
sys.path.insert(0,str(ENGINE/'tools'))
from native_memory_ownership import prepare

class SdkAttachment(unittest.TestCase):
    def test_sdk_provider_attaches_during_deferred_machine_configuration(self):
        fixture=os.environ.get('GCN_MENU_TEST_GXRUNTIME')
        cc=shutil.which(os.environ.get('CC','clang'))
        cmake=shutil.which('cmake');ninja=shutil.which('ninja')
        if not fixture or not all((cc,cmake,ninja)):
            self.skipTest('Set GCN_MENU_TEST_GXRUNTIME and provide Clang, CMake and Ninja')
        runtime=Path(fixture)
        if not (runtime/'include/core/cpu.h').is_file():
            self.skipTest('Pinned native CPU headers required')
        with tempfile.TemporaryDirectory(prefix='gcn-menu-sdk-') as temporary:
            out=Path(temporary);q=lambda path:Path(path).as_posix()
            prepare(runtime/'include/core/cpu.h',ENGINE/'third_party/bluewake/cmake/composite',out/'memory')
            (out/'CMakeLists.txt').write_text(f'''cmake_minimum_required(VERSION 3.25)
project(DeferredMenuSdkContract C)
set(GCNLLR_ROOT "{q(ENGINE)}")
set(GCNLLR_RECOMPCORE "{q(runtime.parent)}")
set(GCNLLR_PYTHON_EXECUTABLE "{q(sys.executable)}")
set(GCNLLR_FIRMWARE_PROVIDER_DIR "{q(ROOT)}")
set(GCNLLR_FIRMWARE_SERVICES_BINARY_DIR "${{CMAKE_BINARY_DIR}}/owner-sdk")
add_library(gcnllr_recompcore_cpu INTERFACE)
target_include_directories(gcnllr_recompcore_cpu INTERFACE "{q(out/'memory/include')}" "{q(ENGINE/'include')}" "{q(runtime/'include')}")
cmake_language(DEFER CALL include "{q(ENGINE/'src/firmware_services/CMakeLists.txt')}")
''')
            build=out/'build'
            for command in ([cmake,'-S',str(out),'-B',str(build),'-G','Ninja',
                             '-DCMAKE_C_COMPILER='+cc,'-DCMAKE_MAKE_PROGRAM='+ninja,'-DCMAKE_BUILD_TYPE=Release'],
                            [cmake,'--build',str(build),'--target','gcnllr_firmware_services','--parallel','1']):
                result=subprocess.run(command,capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stdout+result.stderr)

if __name__=='__main__':unittest.main()
