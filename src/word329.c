#include "word329.h"


void word329_shift_left(struct word329 *out, struct word329 *a, unsigned int shift) {
    if (shift >= 329) {
        word329_clean(out);
        return;
    }
    if (shift == 0) {
        word329_copy(out, a);
        word329_mask_border(out);
        return;
    }

    unsigned int word_shift = shift / 64;
    unsigned int bit_shift  = shift % 64;
    struct word329 tmp;
    word329_clean(&tmp);

    if (bit_shift == 0) {
        for (unsigned int i = word_shift; i < 6; ++i) {
            tmp.w[i] = a->w[i - word_shift];
        }
    } else {
        unsigned int inv_shift = 64 - bit_shift;
        tmp.w[word_shift] = a->w[0] << bit_shift;
        for (unsigned int i = word_shift + 1; i < 6; ++i) {
            tmp.w[i] = (a->w[i - word_shift] << bit_shift) |
                       (a->w[i - word_shift - 1] >> inv_shift);
        }
    }

    word329_mask_border(&tmp);
    word329_copy(out, &tmp);
}

void word329_shift_right(struct word329 *out, struct word329 *a, unsigned int shift) {
    if (shift >= 329) {
        word329_clean(out);
        return;
    }
    if (shift == 0) {
        word329_copy(out, a);
        word329_mask_border(out);
        return;
    }

    unsigned int word_shift = shift / 64;
    unsigned int bit_shift  = shift % 64;
    struct word329 tmp, clean_a;
    word329_clean(&tmp);
    word329_copy(&clean_a, a);
    word329_mask_border(&clean_a);

    unsigned int limit = 6 - word_shift;
    if (bit_shift == 0) {
        for (unsigned int i = 0; i < limit; ++i) {
            tmp.w[i] = clean_a.w[i + word_shift];
        }
    } else {
        unsigned int inv_shift = 64 - bit_shift;
        for (unsigned int i = 0; i + 1 < limit; ++i) {
            tmp.w[i] = (clean_a.w[i + word_shift] >> bit_shift) |
                       (clean_a.w[i + word_shift + 1] << inv_shift);
        }
        tmp.w[limit - 1] = clean_a.w[5] >> bit_shift;
    }

    word329_copy(out, &tmp);
}

void rotl329(struct word329 *out, struct word329 *a, unsigned int shift) {
    shift %= 329;
    if (shift == 0) {
        word329_copy(out, a);
        word329_mask_border(out);
        return;
    }
    struct word329 left, right;
    word329_shift_left(&left, a, shift);
    word329_shift_right(&right, a, 329 - shift);
    for (int i = 0; i < 6; ++i) {
        out->w[i] = left.w[i] | right.w[i];
    }
    word329_mask_border(out);
}

void rotr329(struct word329 *out, struct word329 *a, unsigned int shift) {
    shift %= 329;
    if (shift == 0) {
        word329_copy(out, a);
        word329_mask_border(out);
        return;
    }
    struct word329 right, left;
    word329_shift_right(&right, a, shift);
    word329_shift_left(&left, a, 329 - shift);
    for (int i = 0; i < 6; ++i) {
        out->w[i] = right.w[i] | left.w[i];
    }
    word329_mask_border(out);
}

void word329_xor(struct word329 *out, struct word329 *a, struct word329 *b) {
    for (int i = 0; i < 6; ++i) {
        out->w[i] = a->w[i] ^ b->w[i];
    }
    word329_mask_border(out);
}

void word329_and(struct word329 *out, struct word329 *a, struct word329 *b) {
    for (int i = 0; i < 6; ++i) {
        out->w[i] = a->w[i] & b->w[i];
    }
    word329_mask_border(out);
}