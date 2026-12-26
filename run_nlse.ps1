# Activate environment
conda activate photonics

# Run GPU simulation
python System_NLSE3D_Lindblad_GPU.py --steps 500 --useGPU

# Run FPGA kernel
python fpga_kernel.py --model brainwave.onnx

# Launch Bonsai training
bonsai train --workspace photonics --simulator nlse_wrapper.py
