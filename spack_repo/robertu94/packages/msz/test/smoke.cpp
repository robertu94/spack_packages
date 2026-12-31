#include <api/MSz.h>
#include <cstdlib>
#include <iostream>

int main(int argc, char**) {
    // Exercise the installed target, serial/OpenMP backend, and Zstd code path.
    double original[] = {0., 1., 2., 3., 4., 5., 6., 7.};
    int minima = -1, maxima = -1, labels = -1;
    int accelerator = argc > 1 ? MSZ_ACCELERATOR_OMP : MSZ_ACCELERATOR_NONE;
    if (MSz_count_faults(original, original, minima, maxima, labels,
                         0, 2, 2, 2, accelerator, 0, 2) != MSZ_ERR_NO_ERROR ||
        minima != 0 || maxima != 0 || labels != 0) return 1;

    MSz_edit_t edits[] = {{1, 0.25}, {3, -0.5}};
    char* compressed = nullptr;
    size_t size = 0;
    if (MSz_compress_edits_zstd(2, edits, &compressed, size) != MSZ_ERR_NO_ERROR) return 2;
    MSz_edit_t* decoded = nullptr;
    int count = 0;
    int status = MSz_decompress_edits_zstd(compressed, size, count, &decoded);
    std::free(compressed);
    if (status != MSZ_ERR_NO_ERROR || count != 2) return 3;
    for (int i = 0; i < count; ++i) {
        if (decoded[i].index != edits[i].index || decoded[i].offset != edits[i].offset) return 4;
    }
    status = MSz_apply_edits(original, count, decoded, 2, 2, 2, accelerator, 0, 2);
    std::free(decoded);
    if (status != MSZ_ERR_NO_ERROR || original[1] != 1.25 || original[3] != 2.5) return 5;
    std::cout << "MSZ installed target, backend, and Zstd round trip passed\n";
}
