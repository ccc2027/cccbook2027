// 10.3 unsafe 與 C 函數介面：由 callback.lee 呼叫，又回頭呼叫 Lee 的函數
#include <stdint.h>
/* 這兩個函數由 Lee 程式提供 */
uint64_t lee_square(uint64_t x);
uint64_t lee_progress(uint64_t k);

uint64_t sum_squares(uint64_t n) {
    uint64_t s = 0;
    for (uint64_t i = 1; i <= n; i++) s += lee_square(lee_progress(i));
    return s;
}
