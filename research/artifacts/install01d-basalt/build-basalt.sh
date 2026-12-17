#!/bin/bash
set -euo pipefail

export CUDA_HOME=/usr/local/cuda-13.5
export PATH="$CUDA_HOME/bin:$PATH"

nvcc --version

cd /opt

if [[ ! -d basalt-ada/.git ]]; then
    git clone --depth 1 \
        https://github.com/KurrynDev13/Basalt-Ada.git \
        basalt-ada
fi

cd basalt-ada

echo "===== REVISION BASALT ====="
git rev-parse HEAD

cmake -S . -B build -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CUDA_COMPILER="$CUDA_HOME/bin/nvcc" \
    -DCUDAToolkit_ROOT="$CUDA_HOME" \
    -DCMAKE_CUDA_ARCHITECTURES=89 \
    -DBASALT_MODELS=qwen4exp \
    -DBUILD_TESTING=OFF

cmake --build build --parallel 4 --target basalt

echo "===== COMPILACION FINALIZADA ====="

find build bin -type f -name basalt 2>/dev/null || true
