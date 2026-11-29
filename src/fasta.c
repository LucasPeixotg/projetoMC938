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

void x_function(struct word329 *out, struct word329 *word) {
    struct word329 x1, x2, y;
    rotl329(&x1, word, 1);
    rotl329(&x2, word, 2);

    word329_and(&y, &x1, &x2);
    word329_xor(&y, &y, word);
    word329_xor(out, &y, &x2);
    word329_mask_border(out);
}

void non_linear_layer(struct word329 state[5]) {
    x_function(&state[0], &state[0]);
    x_function(&state[1], &state[1]);
    x_function(&state[2], &state[2]);
    x_function(&state[3], &state[3]);
    x_function(&state[4], &state[4]);
}

void column_parity_mixer(struct word329 state[5], unsigned int r1, unsigned int r2, unsigned int r3) {
    struct word329 parity, theta_result;

    word329_copy(&parity, &state[0]);
    for (int i = 1; i < 5; ++i) {
        word329_xor(&parity, &parity, &state[i]);
    }

    theta(&theta_result, &parity, r1, r2, r3);

    for (int i = 0; i < 5; ++i) {
        word329_xor(&state[i], &state[i], &theta_result);
    }
}

void affine_layer(struct word329 state[5], struct alfa1708 *alfa) {
    struct rotation_amounts rot;
    rotation_amount(&rot, alfa->alfa_r);

    column_parity_mixer(state, rot.r1[0], rot.r2[0], rot.r3[0]);

    rotl329(&state[1], &state[1], (unsigned int)(5  + rot.i_values[0]));
    rotl329(&state[2], &state[2], (unsigned int)(10 + rot.i_values[1]));
    rotl329(&state[3], &state[3], (unsigned int)(15 + rot.i_values[2]));
    rotl329(&state[4], &state[4], (unsigned int)(20 + rot.i_values[3]));
    column_parity_mixer(state, rot.r1[1], rot.r2[1], rot.r3[1]);

    rotl329(&state[1], &state[1], (unsigned int)(19 + rot.j_values[0]));
    rotl329(&state[2], &state[2], (unsigned int)(38 + rot.j_values[1]));
    rotl329(&state[3], &state[3], (unsigned int)(57 + rot.j_values[2]));
    rotl329(&state[4], &state[4], (unsigned int)(76 + rot.j_values[3]));
    column_parity_mixer(state, rot.r1[2], rot.r2[2], rot.r3[2]);

    rotl329(&state[1], &state[1], (unsigned int)(62  + rot.l_values[0]));
    rotl329(&state[2], &state[2], (unsigned int)(124 + rot.l_values[1]));
    rotl329(&state[3], &state[3], (unsigned int)(186 + rot.l_values[2]));
    rotl329(&state[4], &state[4], (unsigned int)(248 + rot.l_values[3]));
    column_parity_mixer(state, rot.r1[3], rot.r2[3], rot.r3[3]);

    for (int i = 0; i < 5; ++i) {
        word329_xor(&state[i], &state[i], &alfa->divided_alfa_c[i]);
    }
}

void fasta_block(struct word329 keystream[5], struct word329 *key, struct alfa1708 alfas[7]) {
    struct word329 masked_key;
    word329_copy(&masked_key, key);
    word329_mask_border(&masked_key);

    struct word329 state[5];
    word329_copy(&state[0], &masked_key);
    rotl329(&state[1], &masked_key, 1);
    rotl329(&state[2], &masked_key, 2);
    rotl329(&state[3], &masked_key, 3);
    rotl329(&state[4], &masked_key, 4);

    for (int i = 0; i < 6; ++i) {
        affine_layer(state, &alfas[i]);
        non_linear_layer(state);
    }

    affine_layer(state, &alfas[6]);

    for (int i = 0; i < 5; ++i) {
        word329_xor(&keystream[i], &state[i], &masked_key);
    }
}

int main() {
    printf("at least compiling");
}