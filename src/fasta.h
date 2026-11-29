#ifndef FASTA_H
#define FASTA_H

#include "word329.h"
#include <stdint.h>

#define MASK_63 0x7FFFFFFFFFFFFFFFULL

// T = (3**8) * (5**4) * (19**4) * (62**4)
#define FASTA_T 7896437765612010000ULL

struct alfa1708 {
    uint64_t alfa_r;
    struct word329 divided_alfa_c[5];
};

/* Saída do Algoritmo 1 (rotation_amount) */
struct rotation_amounts {
    uint64_t r1[4];
    uint64_t r2[4];
    uint64_t r3[4];
    uint64_t i_values[4];
    uint64_t j_values[4];
    uint64_t l_values[4];
};

void generate_alfas(struct alfa1708 alfas[7], uint64_t nonve, uint64_t counter);
void rotation_amount(struct rotation_amounts *out, uint64_t a_r);
void theta(struct word329 *out, struct word329 *word, uint64_t r1, uint64_t r2, uint64_t r3);
void x_function(struct word329 *out, struct word329 *word);
void non_linear_layer(struct word329 state[5]);
void column_parity_mixer(struct word329 state[5], uint64_t r1, uint64_t r2, uint64_t r3);
void affine_layer(struct word329 state[5], struct alfa1708 *alfa);
void fasta_block(struct word329 keystream[5], struct word329 *key, struct alfa1708 alfas[7]);

#endif
