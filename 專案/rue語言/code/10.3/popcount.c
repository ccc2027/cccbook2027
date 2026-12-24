// 10.3 unsafe 與 C 函數介面：給 popcount.rue 呼叫的 C 函數
#include <stdint.h>
uint64_t popcount64(uint64_t x) { return (uint64_t)__builtin_popcountll(x); }
