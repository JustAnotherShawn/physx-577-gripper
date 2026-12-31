"""Compile the PhysX host sources and inspect the setter call path with Clang."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PATCH = HERE/'PhysX-GPU-depenetration-update.patch'
SDK = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[2]/'validation/PhysX-0.6.4'
PAIRS = {
    'include/ScBodyCore.h': ('395c2ac9f9ba76a0387d2956b624a07e40f50ad502f812b6367de387608a1241',
                             '9ae794d0139ebf72b4917bd76cdfca2658eac793fc44c8f97fe4dfa4a3124d2f'),
    'src/ScBodyCore.cpp': ('a3b009ac92ccef171bd067a7b8bc9a516e2fc0ce77c97237ecbf7068bcac9dbe',
                           '17b172a043300c53006b4252a5b614e44a51681a9517ee92d568f528c667bb92')
}
CALLERS = ('NpRigidDynamic', 'NpArticulationLink')
if not __debug__:
    raise RuntimeError('Use normal Python assertions')
assert hashlib.sha256(PATCH.read_bytes()).hexdigest() == '221e5889fe2174af8f515b65e12380d3bfd63a7da281d3e6e18968e35e1252d9'

def function(ir, token):
    parts = re.findall(r'^define [^\n]*' + token + r'[^\n]*\{\n(.*?)^\}', ir, re.M | re.S)
    assert len(parts) == 1, (token, len(parts))
    return parts[0]

with tempfile.TemporaryDirectory(dir=HERE) as tmp:
    wd = Path(tmp)
    env = dict(os.environ, TMPDIR=tmp, CLANG_MODULE_CACHE_PATH=str(wd/'cache'),
               GIT_CEILING_DIRECTORIES=str(HERE))
    def run(*cmd):
        subprocess.run(cmd, cwd=wd, env=env, check=True)
    for folder in ('include', 'source'):
        shutil.copytree(SDK/'physx'/folder, wd/'physx'/folder)
    def sources(patched):
        for name, hashes in PAIRS.items():
            path = wd/'physx/source/simulationcontroller'/name
            data = path.read_bytes().replace(b'\r\n', b'\n')
            path.write_bytes(data)
            assert hashlib.sha256(data).hexdigest() == hashes[int(patched)], path
    sources(False)
    src = wd/'physx/source'
    includes = sorted(str(d) for d in src.rglob('*') if d.is_dir()
                      and not {'windows','compiler','CUDA'} & set(d.relative_to(src).parts))
    cmd = ['clang++', '-std=c++17', '-O1', '-DNDEBUG', '-DPX_PHYSX_STATIC_LIB',
           '-DPX_SUPPORT_PVD=0', '-DPX_SUPPORT_OMNI_PVD=0',
           '-Wno-invalid-offsetof', '-Wno-deprecated-declarations',
           '-Iphysx/include', *['-I'+d for d in includes]]
    force = wd/'features.h'
    def emit(unit):
        path = src / ('simulationcontroller' if unit == 'ScBodyCore' else 'physx') / 'src' / (unit + '.cpp')
        out = wd/(unit+'.ll')
        run(*cmd, '-include', force, '-S', '-emit-llvm', path, '-o', out)
        run('clang++', '-c', out, '-o', wd/(unit+'.o'))
        return out.read_text()
    def select_branch(enabled):
        force.write_text('#include "foundation/PxPreprocessor.h"\n#undef PX_SUPPORT_GPU_PHYSX\n'
                         + '#define PX_SUPPORT_GPU_PHYSX ' + str(int(enabled)) + '\n')
    run('clang++','--version')
    run('git','apply','--check','--whitespace=error', PATCH)
    select_branch(True)
    for unit in CALLERS:
        f = function(emit(unit), 'setMaxDepenetrationVelocity')
        assert 'store float' in f and 'gpu_updateBodySim' not in f and 'setMaxPenetrationBias' not in f
    print('PASS  Original callers store the bias without a direct GPU update', flush=True)
    run('git','apply','--whitespace=error', PATCH)
    sources(True)
    for enabled in (False, True):
        select_branch(enabled)
        core = function(emit('ScBodyCore'), 'setMaxPenetrationBias')
        assert 'store float' in core
        assert ('gpu_updateBodySim' in core) == enabled
        if enabled:
            assert 'null' in core and core.index('store float') < core.index('gpu_updateBodySim')
        for unit in CALLERS:
            f = function(emit(unit), 'setMaxDepenetrationVelocity')
            assert 'setMaxPenetrationBias' in f and 'fneg' in f
        print(f'PASS  PX_SUPPORT_GPU_PHYSX={int(enabled)}  Three host objects compiled and setter calls verified', flush=True)
    run('git','apply','--reverse','--check', PATCH)
    run('git','apply','--reverse', PATCH)
    sources(False)
    print('PASS  Reverse patch restores both original files')

