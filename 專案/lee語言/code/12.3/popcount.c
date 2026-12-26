// 12.3 unsafe與C函數介面
#include <stdint.h>
uint64_t popcount64(uint64_t x) { return (uint64_t)__builtin_popcountll(x); }
