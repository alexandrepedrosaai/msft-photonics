# ============================
# native/cpp/CMakeLists.txt
# ============================
cmake_minimum_required(VERSION 3.10)
project(NLSE_Lindblad_CPP LANGUAGES CXX CUDA)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CUDA_STANDARD 17)

find_package(FFTW3 REQUIRED)
find_package(pybind11 REQUIRED)

include_directories(${FFTW3_INCLUDE_DIRS})
include_directories(${pybind11_INCLUDE_DIRS})
include_directories(${CMAKE_CURRENT_SOURCE_DIR})

add_library(nlse_cpu STATIC engine.cpp)
target_link_libraries(nlse_cpu PRIVATE FFTW3::fftw3)

add_library(nlse_cuda STATIC engine.cu)
set_target_properties(nlse_cuda PROPERTIES CUDA_SEPARABLE_COMPILATION ON)

pybind11_add_module(nlse_bindings bindings.cpp)
target_link_libraries(nlse_bindings PRIVATE nlse_cpu nlse_cuda FFTW3::fftw3)

add_executable(test_engine tests/test_engine.cpp)
target_link_libraries(test_engine PRIVATE nlse_cpu FFTW3::fftw3)

# ============================
# native/cpp/bindings.cpp
# ============================
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "engine.cpp"

namespace py = pybind11;

PYBIND11_MODULE(nlse_bindings, m) {
    py::class_<NLSE3D_Lindblad_CPU>(m, "NLSE3D_Lindblad_CPU")
        .def(py::init<int,int,int,double,double,double,double>())
        .def("initialize_gaussian", &NLSE3D_Lindblad_CPU::initialize_gaussian)
        .def("add_lindblad", [](NLSE3D_Lindblad_CPU &eng, double rate){
            eng.add_lindblad(loss_operator(rate));
        })
        .def("step", &NLSE3D_Lindblad_CPU::step)
        .def("energy", &NLSE3D_Lindblad_CPU::energy);

    m.def("loss_operator", &loss_operator);
    m.def("phase_damping", &phase_damping);
}

# ============================
# native/cuda/engine.cu
# ============================
#include <cuda_runtime.h>
#include <vector>
#include <complex>
#include <iostream>

using cplx = thrust::complex<double>;

__global__ void kernel_loss(cplx* psi, int N, double rate){
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if(i < N){
        psi[i] *= (1.0 - rate);
    }
}

class NLSE3D_Lindblad_CUDA {
public:
    int nx, ny, nz;
    double dt;
    cplx* d_psi;

    NLSE3D_Lindblad_CUDA(int nx_, int ny_, int nz_, double dt_)
        : nx(nx_), ny(ny_), nz(nz_), dt(dt_)
    {
        size_t N = nx * ny * nz;
        cudaMalloc(&d_psi, N * sizeof(cplx));
        cudaMemset(d_psi, 0, N * sizeof(cplx));
        std::cout << "CUDA NLSE engine initialized\n";
    }

    ~NLSE3D_Lindblad_CUDA(){
        cudaFree(d_psi);
    }

    void initialize_gaussian(double width){
        size_t N = nx * ny * nz;
        std::vector<cplx> tmp(N);
        for(int x=0;x<nx;x++){
            for(int y=0;y<ny;y++){
                for(int z=0;z<nz;z++){
                    double X=x-nx/2.0, Y=y-ny/2.0, Z=z-nz/2.0;
                    tmp[z + nz*(y + ny*x)] = exp(-(X*X+Y*Y+Z*Z)/(width*width));
                }
            }
        }
        cudaMemcpy(d_psi, tmp.data(), N*sizeof(cplx), cudaMemcpyHostToDevice);
    }

    void apply_loss(double rate){
        size_t N = nx * ny * nz;
        int block = 256;
        int grid = (N + block - 1) / block;
        kernel_loss<<<grid, block>>>(d_psi, N, rate);
        cudaDeviceSynchronize();
    }

    void step(){
        apply_loss(0.01);
    }
};

# ============================
# native/cpp/tests/test_engine.cpp
# ============================
#include <iostream>
#include "engine.cpp"

int main(){
    NLSE3D_Lindblad_CPU eng(16,16,16,0.2,0.2,0.2,0.01);
    eng.initialize_gaussian(3.0);
    eng.add_lindblad(loss_operator(0.02));

    for(int i=0;i<10;i++){
        eng.step();
        std::cout << "Step " << i
                  << " Energy=" << eng.energy() << "\n";
    }

    std::cout << "CPU test complete\n";
    return 0;
}
