#ifndef WORD329_H
#define WORD329_H

#include <stdint.h>

// 55 zeros and 9 ones
#define WORD329_TOP_MASK 0x00000000000001FFULL


typedef struct {
    uint64_t w[6];
} word329_t;

static inline void word329_clean(word329_t *a) {
    for (int i = 0; i < 6; ++i) {
        a->w[i] = 0ULL;
    }
}

static inline void word329_copy(word329_t *out, const word329_t *src) {
    for (int i = 0; i < 6; ++i) {
        out->w[i] = src->w[i];
    }
}

static inline void word329_mask_border(word329_t *a) {
    a->w[5] &= WORD329_TOP_MASK;
}

void rotl329(word329_t *out, const word329_t *a, unsigned int shift);

void rotr329(word329_t *out, const word329_t *a, unsigned int shift);

#endif