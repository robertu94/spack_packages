# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakeBuilder, CMakePackage
from spack_repo.builtin.build_systems.cuda import CudaPackage

from spack.package import conflicts, depends_on, license, maintainers, variant, version


def try_le(arch, minimum):
    try:
        return int(arch) < minimum
    except ValueError:
        return False


class HuangSc26(CMakePackage, CudaPackage):
    """Huang's SC26 GPU error-bounded lossy compressor (upstream SZ-GPU/FSZ)."""

    homepage = "https://github.com/szcompressor/SZ-GPU"
    url = "https://github.com/szcompressor/SZ-GPU/archive/refs/tags/v1.0.1.tar.gz"
    git = "https://github.com/szcompressor/SZ-GPU.git"

    maintainers("robertu94")
    license("BSD-3-Clause")

    version("1.0.1", sha256="b1c5328e288b9cbbc38c5677188c733a2027fd94c535395f542e43fb87d0f672")

    variant("cuda", default=True, description="Build with CUDA (required)")
    variant("shared", default=True, description="Also build the shared library")
    variant("tools", default=True, description="Build the szgpu command-line tool")
    variant("examples", default=False, description="Build examples")
    variant("fortran", default=False, description="Build the Fortran interface")

    conflicts("~cuda", msg="SZ-GPU requires CUDA")
    for arch in [sm for sm in CudaPackage.cuda_arch_values if try_le(sm, 80)]:
        conflicts(
            "cuda_arch=" + arch, when="+cuda", msg="Compute capability 8.0 or newer is required"
        )

    depends_on("cxx", type="build")
    # The optional Fortran interface is disabled by default.
    depends_on("fortran", when="+fortran", type="build")
    depends_on("cmake@3.18:", type="build")
    depends_on("cuda@12:")

    def cmake_args(self):
        args = [
            self.define_from_variant("SZGPU_BUILD_SHARED", "shared"),
            self.define_from_variant("SZGPU_BUILD_TOOLS", "tools"),
            self.define_from_variant("SZGPU_BUILD_EXAMPLES", "examples"),
            self.define_from_variant("SZGPU_BUILD_FORTRAN", "fortran"),
            # The upstream tests execute GPU kernels and require a CUDA device.
            self.define("SZGPU_BUILD_TESTS", self.run_tests),
        ]
        if self.spec.variants["cuda_arch"].value != ("none",):
            args.append(CMakeBuilder.define_cuda_architectures(self))
        return args
