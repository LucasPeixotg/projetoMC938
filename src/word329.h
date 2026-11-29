#ifndef WORD329_H
#define WORD329_H

#include <stdint.h>

// 55 zeros and 9 ones
#define WORD329_TOP_MASK 0x00000000000001FFULL


struct word329 {
    uint64_t w[6];
};

static inline void word329_clean(struct word329 *a) {
    for (int i = 0; i < 6; ++i) {
        a->w[i] = 0ULL;
    }
}

static inline void word329_copy(struct word329 *out, struct word329 *src) {
    for (int i = 0; i < 6; ++i) {
        out->w[i] = src->w[i];
    }
}

static inline void word329_mask_border(struct word329 *a) {
    a->w[5] &= WORD329_TOP_MASK;
}

void rotl329(struct word329 *out, struct word329 *a, unsigned int shift);

void rotr329(struct word329 *out, struct word329 *a, unsigned int shift);

void word329_xor(struct word329 *out, struct word329 *a, struct word329 *b);

void word329_and(struct word329 *out, struct word329 *a, struct word329 *b);

#endif