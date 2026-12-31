# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack_repo.builtin.build_systems.cuda import CudaPackage

from spack.package import conflicts, depends_on, license, maintainers, variant, version


class Szgpu(CMakePackage, CudaPackage):
    """SZ-GPU (formerly FSZ), a GPU error-bounded lossy compressor."""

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
    for arch in CudaPackage.cuda_arch_values:
        if int("".join(filter(str.isdigit, arch))) < 80:
            conflicts("cuda_arch=" + arch, msg="SZ-GPU requires compute capability 8.0 or newer")

    depends_on("cxx", type="build")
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
            args.append(
                self.define("CMAKE_CUDA_ARCHITECTURES", self.spec.variants["cuda_arch"].value)
            )
        return args
