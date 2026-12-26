# native/cpp/python/setup.py
# Build script for NLSE-Lindblad pybind11 extension
import os
import sys
import sysconfig
from setuptools import setup, Extension
from setuptools.command.build_ext import build_ext

# ------------------------------------------------------------
# Helper: detect CUDA
# ------------------------------------------------------------

def find_cuda_home():
    candidates = [
        "/usr/local/cuda",
        "/usr/local/cuda-12",
        "/usr/local/cuda-11",
        "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v12.0",
        "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11.8",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None

CUDA_HOME = find_cuda_home()
HAS_CUDA = CUDA_HOME is not None

# ------------------------------------------------------------
# Compiler flags
# ------------------------------------------------------------

cxx_flags = ["-std=c++17", "-O3"]
cuda_flags = ["-std=c++17", "-O3"]

if sys.platform == "win32":
    cxx_flags = ["/std:c++17", "/O2"]
    cuda_flags = ["-std=c++17", "-O3"]

# ------------------------------------------------------------
# Extension sources
# ------------------------------------------------------------

sources = [
    "../engine.cpp",
    "../bindings.cpp"
]

if HAS_CUDA:
    sources.append("../engine.cu")

# ------------------------------------------------------------
# Include directories
# ------------------------------------------------------------

include_dirs = [
    "../include",
    sysconfig.get_paths()["include"]
]

# ------------------------------------------------------------
# Library directories
# ------------------------------------------------------------

library_dirs = []
libraries = ["fftw3"]

if HAS_CUDA:
    library_dirs.append(os.path.join(CUDA_HOME, "lib64"))
    libraries.extend(["cudart"])

# ------------------------------------------------------------
# Custom build class
# ------------------------------------------------------------

class BuildExt(build_ext):
    def build_extensions(self):
        for ext in self.extensions:
            if HAS_CUDA:
                ext.extra_compile_args = {
                    "cxx": cxx_flags,
                    "nvcc": cuda_flags
                }
            else:
                ext.extra_compile_args = cxx_flags
        super().build_extensions()

# ------------------------------------------------------------
# Extension definition
# ------------------------------------------------------------

nlse_ext = Extension(
    "nlse_bindings",
    sources=sources,
    include_dirs=include_dirs,
    library_dirs=library_dirs,
    libraries=libraries,
    language="c++"
)

# ------------------------------------------------------------
# Setup
# ------------------------------------------------------------

setup(
    name="nlse-lindblad",
    version="0.1.0",
    description="NLSE-Lindblad C++/CUDA engine with pybind11 bindings",
    author="AI Mode (Microsoft Bing)",
    ext_modules=[nlse_ext],
    cmdclass={"build_ext": BuildExt},
    zip_safe=False,
)
