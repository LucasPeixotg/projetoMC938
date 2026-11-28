import hashlib
import math

# constants
MASK_63 = (1 << 63) - 1
MASK_329 = (1 << 329) - 1
MASK_11956 = (1 << 11956) - 1
MASK_1708 = (1 << 1708) - 1
BLOCK_SIZE = 1645
T = (3**8) * (5**4) * (19**4) * (62**4)

def rotl(word: int, shift: int) -> int:
    """left rotation of 329 bits"""
    shift %= 329
    return ((word << shift) | (word >> (329 - shift))) & MASK_329

def rotr(word: int, shift: int) -> int:
    """right rotation of 329 bits"""
    shift %= 329
    return ((word >> shift) | (word << (329 - shift))) & MASK_329

def generate_alfas(nonce: int, counter: int) -> list[int]:
    """ generate alfas from nonce and counter using shake256 """
    shake = hashlib.shake_256()

    nonce_bytes = nonce.to_bytes(16, byteorder="little", signed=False)
    counter_bytes = counter.to_bytes(8, byteorder="little", signed=False)

    shake.update(nonce_bytes)
    shake.update(counter_bytes)

    raw_bytes = shake.digest(1495)
    xof_bits = int.from_bytes(raw_bytes, byteorder="little") & MASK_11956

    alfas = [(xof_bits >> (1708 * j)) & MASK_1708 for j in range(7)]
    return alfas

def rotation_amount(a_r: int) -> list[list[int]]:
    B = a_r % T

    r1 = [0, 0, 0, 0]
    for t in range(4):
        r1[t] = 1 + (B % 3)
        B //= 3

    r2 = [0, 0, 0, 0]
    r3 = [0, 0, 0, 0]
    for t in range(4):
        r2[t] = 4 + (B % 3)
        r3[t] = 7 + ((2 * r1[t] + r2[t] + 1) % 3)
        B //= 3

    i_values = [0, 0, 0, 0]
    for t in range(4):
        i_values[t] = B % 5
        B //= 5

    j_values = [0, 0, 0, 0]
    for t in range(4):
        j_values[t] = B % 19
        B //= 19

    l_values = [0, 0, 0, 0]
    for t in range(4):
        l_values[t] = B % 62
        B //= 62

    return r1, r2, r3, i_values, j_values, l_values


def theta(word: int, r1: int, r2: int, r3: int) -> int:
    return word ^ rotl(word, r1) ^ rotl(word, r2) ^ rotl(word, r3) 

def x_function(word: int) -> int:
    """
    yi = xi+1xi+2 + xi + xi+2.
    """
    x1 = rotl(word, 1)
    x2 = rotl(word, 2)
    y = ((x1 & x2) ^ word ^ x2) & MASK_329
    return y

def non_linear_layer(state: list[int]) -> list[int]:
    return [
        x_function(state[0]),
        x_function(state[1]),
        x_function(state[2]),
        x_function(state[3]),
        x_function(state[4]),
    ]

def column_parity_mixer(state: list[int], r1: int, r2: int, r3: int) -> list[int]:
    w0, w1, w2, w3, w4 = state
    theta_result = theta(w0 ^ w1 ^ w2 ^ w3 ^ w4, r1, r2, r3)
    return [
        w0 ^ theta_result,
        w1 ^ theta_result,
        w2 ^ theta_result,
        w3 ^ theta_result,
        w4 ^ theta_result
    ]

def affine_layer(state: list[int], alfa: int) -> list[int]:
    alfa_r = alfa & MASK_63
    
    full_alfa_c = alfa >> 63
    divided_alfa_c = [(full_alfa_c >> (329 * i)) & MASK_329 for i in range(5)]

    r1, r2, r3, i_values, j_values, l_values = rotation_amount(alfa_r)

    w0, w1, w2, w3, w4 = state

    w0, w1, w2, w3, w4 = column_parity_mixer([w0, w1, w2, w3, w4], r1[0], r2[0], r3[0])
    
    w1 = rotl(w1, 5 + i_values[0])
    w2 = rotl(w2, 10 + i_values[1])
    w3 = rotl(w3, 15 + i_values[2])
    w4 = rotl(w4, 20 + i_values[3])
    w0, w1, w2, w3, w4 = column_parity_mixer([w0, w1, w2, w3, w4], r1[1], r2[1], r3[1])

    w1 = rotl(w1, 19 + j_values[0])
    w2 = rotl(w2, 38 + j_values[1])
    w3 = rotl(w3, 57 + j_values[2])
    w4 = rotl(w4, 76 + j_values[3])
    w0, w1, w2, w3, w4 = column_parity_mixer([w0, w1, w2, w3, w4], r1[2], r2[2], r3[2])

    w1 = rotl(w1, 62 + l_values[0])
    w2 = rotl(w2, 124 + l_values[1])
    w3 = rotl(w3, 186 + l_values[2])
    w4 = rotl(w4, 248 + l_values[3])
    w0, w1, w2, w3, w4 = column_parity_mixer([w0, w1, w2, w3, w4], r1[3], r2[3], r3[3])

    return [
        w0 ^ divided_alfa_c[0], 
        w1 ^ divided_alfa_c[1], 
        w2 ^ divided_alfa_c[2], 
        w3 ^ divided_alfa_c[3], 
        w4 ^ divided_alfa_c[4]
    ]

def fasta_block(key: int, nonce: int, counter: int):
    """ generate fasta keystream block """
    key &= MASK_329

    state = [
        key, 
        rotl(key, 1),
        rotl(key, 2),
        rotl(key, 3),
        rotl(key, 4),
    ]

    alfas = generate_alfas(nonce, counter) 

    for i in range(6):
        state = affine_layer(state, alfas[i])
        state = non_linear_layer(state)
    state = affine_layer(state, alfas[6])

    keystream = 0
    for i in range(5):
        keystream |= (state[i] ^ key) << ((4-i) * 329)

    return keystream

def generate_keystream(key: int, nonce: int, num_bytes: int, start_counter: int) -> bytes:
    """ generate a keystream made from multiple fasta blocks """
    total_bits = num_bytes * 8
    num_blocks = math.ceil(total_bits / BLOCK_SIZE)

    bit_stream = 0
    for i in range(num_blocks):
        block = fasta_block(key, nonce, start_counter + i)
        bit_stream |= block << (i * BLOCK_SIZE)

    total_bits_mask = (1 << total_bits) - 1
    bit_stream &= total_bits_mask

    return bit_stream.to_bytes(num_bytes, byteorder="little")

def fasta_encode(key: int, nonce: int, plaintext: bytes, start_counter: int = 0) -> bytes:
    """ apply the fasta keystream to a plaintext """
    keystream = generate_keystream(
        key, nonce, len(plaintext), start_counter=start_counter
    )
    result = bytes(0)
    for text, stream in zip(plaintext, keystream):
        result += bytes([text ^ stream])
    return result

if __name__ == "__main__":
    key = 8921634871234
    nonce = 0x1234ABCD1234ABCD

    plaintext = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor"
    plaintext_bytes = plaintext.encode("utf-8")
    encoded = fasta_encode(key, nonce, plaintext_bytes)
    decoded = fasta_encode(key, nonce, encoded)
    decoded = decoded.decode("utf-8")

    print(f"plaintext : {plaintext}")
    print(f"encoded   : {encoded}")
    print(f"decoded   : {decoded}")

    assert decoded == plaintext, "decoding failed"