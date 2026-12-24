// 10.3 unsafe 與 C 函數介面：故意寫錯的 C 函數，Rue 檢查不到
#include <stdint.h>
uint64_t popcount64(uint64_t x) { return 99; }
