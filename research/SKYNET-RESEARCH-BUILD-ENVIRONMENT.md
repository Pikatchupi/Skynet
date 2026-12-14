# Skynet-Research — development environment

Decision requested by user 2026-12-14: include a reusable development/build environment in the final clean Skynet deployment. Do not create another container now; current CT259 remains the temporary DonSeTch development lab. Keep build dependencies separate from production runtime services.

Baseline tooling proposed: build-essential (GCC/G++/Make), Clang/LLVM/LLD, rustup/Cargo, CMake/Ninja/NASM, Python/pip/uv, Node.js/npm, Git/GitHub CLI, pkg-config, jq/curl/GNU time, ccache. Pin project-specific versions using upstream manifests and CI, install missing standard dependencies rather than invent workarounds. Keep source, build artifacts and dependency caches organized. Credentials must not enter repositories. Support reproducible upstream builds, regression tests, forks and pull requests. Size CPU/RAM/storage according to actual compilation workloads, avoid contention with inference. No new environment provisioned by this decision.

Current DonSeTch lab: CT259 /opt/donsetch-dev upstream 399f06a, Rust 1.98.1 via rustup pinned by rust-toolchain.toml; installed native build dependencies. RAM16GiB, rootfs40G, configured cores8 but observed nproc4; swap1GiB. Baseline build requested using upstream dist-thin profile, --locked --features ocr,http, jobs4; result not yet provided. Runtime CT251 remains unchanged.
