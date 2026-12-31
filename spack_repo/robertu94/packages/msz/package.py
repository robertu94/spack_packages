# Copyright 2013-2024 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakeBuilder, CMakePackage
from spack_repo.builtin.build_systems.cuda import CudaPackage
from spack.package import *


class Msz(CMakePackage, CudaPackage):
    """Correct Morse-Smale segmentations in error-bounded lossy compressors."""

    homepage = "https://github.com/YuxiaoLi1234/MSz"
    url = "https://github.com/YuxiaoLi1234/MSz/archive/refs/tags/v0.0.3.tar.gz"
    git = "https://github.com/YuxiaoLi1234/MSz"

    maintainers("YuxiaoLi1234", "robertu94")

    license("MIT", checked_by="robertu94")

    # The standalone test compiles a consumer of the installed CMake target.
    test_requires_compiler = True

    version("main", branch="main")
    version("0.0.3", sha256="19602e5b97bbe1f01fd9b5f1751b6030aaa5a99c925f7afd9a2de15ccabdc0e3")
    version("0.0.2", sha256="7f88bf29b6ab7035246173c59b5fa6e3c6b31cab53e5b241530ae7bf72befa13")
    version("0.0.1", sha256="504bed79593ec7605a4a3c63cb038163e9de6fea8f8d75487001612e83bd9073")

    variant("zstd", default=True, description="Enable Zstd compression")
    variant("cuda", default=False, description="Enable CUDA support")
    variant("openmp", default=False, description="Enable OpenMP for parallelism")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("zstd build_system=cmake", when="+zstd")
    depends_on("cuda", when="+cuda")
    depends_on("cmake@3.19:", type="build")
    depends_on("cmake@3.20:", type="build", when="@0.0.3:")

    patch("fix-0.0.3-build.patch", when="@0.0.3")
    patch("enable-zstd.patch", when="@0.0.3:")
    patch("fix-0.0.2-zstd.patch", when="@0.0.2")

    def cmake_args(self):
        # Releases through 0.0.2 predate the namespaced CMake options.
        option_prefix = "ENABLE_" if self.spec.satisfies("@:0.0.2") else "MSZ_ENABLE_"
        args = [
            self.define_from_variant(option_prefix + "ZSTD", "zstd"),
            self.define_from_variant(option_prefix + "OPENMP", "openmp"),
            self.define_from_variant(option_prefix + "CUDA", "cuda"),
            self.define("BUILD_EXAMPLES", False),
            # The library package must not fetch pybind11 or install into a system Python.
            self.define("BUILD_PYTHON", False),
        ]
        if "+cuda" in self.spec:
            args.append(CMakeBuilder.define_cuda_architectures(self))
        return args

    def test_round_trip(self):
        """Consume the installed CMake target and round-trip nonempty edits."""
        if "~zstd" in self.spec:
            raise SkipTest("The edit compression test requires +zstd")
        cmake = self.spec["cmake"].command
        cmake(
            "-S",
            self.test_suite.current_test_data_dir,
            "-B",
            ".",
            self.define("CMAKE_PREFIX_PATH", self.prefix),
        )
        cmake("--build", ".")
        smoke = Executable("./msz_smoke")
        smoke()
        if "+openmp" in self.spec:
            smoke("openmp")
