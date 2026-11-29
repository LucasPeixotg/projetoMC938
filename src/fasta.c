#include "fasta.h"

#include <stdio.h>

void rotation_amount(struct rotation_amounts *out, uint64_t a_r) {
    uint64_t B = (a_r & MASK_63) % FASTA_T;

    for (int t = 0; t < 4; ++t) {
        out->r1[t] = 1 + (B % 3);
        B /= 3;
    }

    for (int t = 0; t < 4; ++t) {
        out->r2[t] = 4 + (B % 3);
        out->r3[t] = 7 + ((2 * out->r1[t] + out->r2[t] + 1) % 3);
        B /= 3;
    }

    for (int t = 0; t < 4; ++t) {
        out->i_values[t] = B % 5;
        B /= 5;
    }

    for (int t = 0; t < 4; ++t) {
        out->j_values[t] = B % 19;
        B /= 19;
    }

    for (int t = 0; t < 4; ++t) {
        out->l_values[t] = B % 62;
        B /= 62;
    }
}

void theta(struct word329 *out, struct word329 *word, unsigned int  r1, unsigned int  r2, unsigned int  r3) {
    struct word329 w_r1, w_r2, w_r3;
    rotl329(&w_r1, word, r1);
    rotl329(&w_r2, word, r2);
    rotl329(&w_r3, word, r3);

    word329_xor(out, word, &w_r1);
    word329_xor(out, out, &w_r2);
    word329_xor(out, out, &w_r3);
}


int main() {
    printf("at least compiling");
}