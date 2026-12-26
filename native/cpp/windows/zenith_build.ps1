# =====================================================================
# Zenith ML/DL – Windows CUDA + FFTW + pybind11 Build Environment
# Author: AI Mode (Microsoft Bing)
# =====================================================================

# -----------------------------
# Section 1 — Environment Setup
# -----------------------------

Write-Host "=== Zenith ML/DL Build Environment ==="

$ErrorActionPreference = "Stop"

function Require-Program($name, $cmd) {
    Write-Host "Checking $name..."
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        Write-Host "$name not found. Install it first."
        exit 1
    }
}

Require-Program "Git" "git"
Require-Program "CMake" "cmake"
Require-Program "Ninja" "ninja"
Require-Program "Python" "python"

# -----------------------------
# Section 2 — CUDA Toolkit
# -----------------------------

Write-Host "`n=== Checking CUDA Toolkit ==="

$cudaPaths = @(
    "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.0",
    "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8"
)

$CUDA_HOME = $null
foreach ($p in $cudaPaths) {
    if (Test-Path $p) {
        $CUDA_HOME = $p
        break
    }
}

if ($CUDA_HOME -eq $null) {
    Write-Host "CUDA Toolkit not found. Install CUDA 12.x."
    exit 1
}

Write-Host "CUDA found at $CUDA_HOME"

$env:CUDA_HOME = $CUDA_HOME
$env:PATH += ";$CUDA_HOME\bin"

# -----------------------------
# Section 3 — FFTW (Windows)
# -----------------------------

Write-Host "`n=== Installing FFTW (Windows) ==="

$fftwDir = "$PWD\external\fftw"
if (-not (Test-Path $fftwDir)) {
    New-Item -ItemType Directory -Path $fftwDir | Out-Null
}

$fftwZip = "$fftwDir\fftw-3.3.10-dll64.zip"
$fftwUrl = "https://www.fftw.org/fftw-3.3.10-dll64.zip"

if (-not (Test-Path $fftwZip)) {
    Write-Host "Downloading FFTW..."
    Invoke-WebRequest -Uri $fftwUrl -OutFile $fftwZip
}

Write-Host "Extracting FFTW..."
Expand-Archive -Path $fftwZip -DestinationPath $fftwDir -Force

$env:FFTW_HOME = "$fftwDir"

# -----------------------------
# Section 4 — pybind11
# -----------------------------

Write-Host "`n=== Installing pybind11 ==="
python -m pip install pybind11

# -----------------------------
# Section 5 — Project Structure
# -----------------------------

Write-Host "`n=== Preparing Project Structure ==="

$root = "$PWD"
$srcCpp = "$root\native\cpp"
$srcCuda = "$root\native\cuda"
$includeDir = "$root\native\cpp\include"

$dirs = @($srcCpp, $srcCuda, $includeDir, "$root\build")
foreach ($d in $dirs) {
    if (-not (Test-Path $d)) {
        New-Item -ItemType Directory -Path $d | Out-Null
    }
}

# -----------------------------
# Section 6 — Extended Lindblad Operators
# -----------------------------

Write-Host "`n=== Writing extended Lindblad operators ==="

$operatorsFile = "$includeDir\operators.hpp"

@"
#pragma once
#include <complex>
#include <vector>
#include <string>
#include <functional>

using cplx = std::complex<double>;

struct LindbladOp {
    std::string name;
    double rate;
    std::function<void(std::vector<cplx>&)> kernel;
};

inline LindbladOp loss(double r) {
    return {"loss", r, [r](auto& psi){
        for (auto& x : psi) x *= (1.0 - r);
    }};
}

inline LindbladOp phase(double r) {
    return {"phase", r, [r](auto& psi){
        for (auto& x : psi) x *= std::exp(cplx(0, -r));
    }};
}

inline LindbladOp majorana_topological(double r) {
    return {
        "majorana_topological",
        r,
        [r](auto& psi){
            // Safe placeholder: topological phase twist
            for (auto& x : psi) {
                double mag = std::abs(x);
                double ang = std::arg(x);
                x = std::polar(mag, ang + r * 0.001);
            }
        }
    };
}
"@ | Set-Content $operatorsFile

# -----------------------------
# Section 7 — CUDA Engine Stub
# -----------------------------

Write-Host "`n=== Writing CUDA engine ==="

$cudaFile = "$srcCuda\engine.cu"

@"
#include <cuda_runtime.h>
#include <thrust/complex.h>

using cplx = thrust::complex<double>;

__global__ void kernel_loss(cplx* psi, int N, double rate){
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if(i < N) psi[i] *= (1.0 - rate);
}

extern "C" void nlse_cuda_step(cplx* dpsi, int N, double rate){
    int block = 256;
    int grid = (N + block - 1) / block;
    kernel_loss<<<grid, block>>>(dpsi, N, rate);
    cudaDeviceSynchronize();
}
"@ | Set-Content $cudaFile

# -----------------------------
# Section 8 — CMakeLists
# -----------------------------

Write-Host "`n=== Writing CMakeLists ==="

$cmakeFile = "$srcCuda\CMakeLists.txt"

@"
cmake_minimum_required(VERSION 3.10)
project(NLSE_CUDA LANGUAGES CUDA CXX)

set(CMAKE_CUDA_STANDARD 17)
set(CMAKE_CUDA_SEPARABLE_COMPILATION ON)

add_library(nlse_cuda STATIC engine.cu)

find_package(CUDAToolkit REQUIRED)
target_link_libraries(nlse_cuda PRIVATE CUDA::cudart)
"@ | Set-Content $cmakeFile

# -----------------------------
# Section 9 — Build
# -----------------------------

Write-Host "`n=== Configuring CMake ==="

cmake -S $root -B "$root\build" -G "Ninja" `
    -DCMAKE_CUDA_STANDARD=17 `
    -DFFTW_HOME="$env:FFTW_HOME" `
    -DCMAKE_BUILD_TYPE=Release

Write-Host "`n=== Building ==="
cmake --build "$root\build"

Write-Host "`n=== Zenith ML/DL Build Complete ==="
