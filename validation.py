import os 
import random
import shutil
import subprocess

import fasta

BLOCK_SIZE_BITS = 1645
MASK_63 = (1 << 63) - 1
MASK_329 = (1 << 329) - 1
MASK_1645 = (1 << 1645) - 1
MASK_1708 = (1 << 1708) - 1
REFERENCE_DIR = "reference_implementation"
CIPHERTEXT_DIR = "ciphertexts"
PLAINTEXT_DIR = "plaintexts"
ALPHAS_DIR = "alfas"
KEYS_DIR = "keys"

def format_block_to_52_words(block_int: int) -> str:
    """ convert 1645 bits to 52 32 bit words """
    block_int &= MASK_1645
    words = [(block_int >> (32 * j)) & 0xFFFFFFFF for j in range(51, -1, -1)]
    return " ".join(f"{w:08x}" for w in words) + " "


def generate_plaintexts(count: int, *, min_blocks: int = 1, max_blocks: int = 5, seed: int = 1234) -> list[str]:
    """ generate and save multiple plaintext.txt"""
    rng = random.Random(seed)
    os.makedirs(PLAINTEXT_DIR, exist_ok=True)
    generated_files = []

    for idx in range(count):
        num_blocks = rng.randint(min_blocks, max_blocks)
        filepath = os.path.join(PLAINTEXT_DIR, f"plaintext_{idx}.txt")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"{num_blocks}\n")
            for _ in range(num_blocks):
                block_val = rng.getrandbits(BLOCK_SIZE_BITS)
                f.write(format_block_to_52_words(block_val) + "\n")

        generated_files.append(filepath)

    return generated_files


def read_plaintext_txt(filepath: str) -> list[int]:
    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    num_blocks = int(lines[0])
    blocks = []
    for i in range(1, num_blocks + 1):
        words_hex = lines[i].split()
        assert len(words_hex) == 52, f"Esperadas 52 palavras na linha {i}, obtidas {len(words_hex)}."
        block_val = 0
        
        for idx_from_msb, w_hex in enumerate(words_hex):
            j = 51 - idx_from_msb
            block_val |= int(w_hex, 16) << (32 * j)
        blocks.append(block_val & MASK_1645)

    return blocks

def generate_ciphertext_batch(plaintext_files: list[str]) -> None:
    """
    for each plaintext_i.txt:
      1. copy to reference_implementation/originalPlaintext.txt
      2. run the reference_implementation/testProgram
      3. move reference_implementation/decryptedPlaintext.txt to ciphertexts/ciphertext_i.txt
         move reference_implementation/alfas.txt to alfas/alfas_i.txt
         move reference_implementation/key.txt to keys/key_i.txt
    """
    os.makedirs(CIPHERTEXT_DIR, exist_ok=True)
    os.makedirs(ALPHAS_DIR, exist_ok=True)
    os.makedirs(KEYS_DIR, exist_ok=True)

    target_plaintext = os.path.join(REFERENCE_DIR, "originalPlaintext.txt")
    generated_ciphertext = os.path.join(REFERENCE_DIR, "ciphertext.txt")
    generated_alfas = os.path.join(REFERENCE_DIR, "alfas.txt")
    generated_key = os.path.join(REFERENCE_DIR, "key.txt")
    executable = os.path.join(".", "testProgram")

    ciphertext_files: list[str] = []
    alphas_files: list[str] = []
    key_files: list[str] = []

    for i, pt_path in enumerate(plaintext_files):
        shutil.copy2(pt_path, target_plaintext)

        subprocess.run([executable], cwd=REFERENCE_DIR, check=True)

        dest_ct = os.path.join(CIPHERTEXT_DIR, f"ciphertext_{i}.txt")
        shutil.move(generated_ciphertext, dest_ct)
        ciphertext_files.append(dest_ct)

        dest_alphas = os.path.join(ALPHAS_DIR, f"alfas_{i}.txt")
        shutil.move(generated_alfas, dest_alphas)
        alphas_files.append(dest_alphas)

        if os.path.exists(generated_key):
            dest_key = os.path.join(KEYS_DIR, f"key_{i}.txt")
            shutil.move(generated_key, dest_key)
            key_files.append(dest_key)

    return ciphertext_files, alphas_files, key_files

def hex_words_to_int(hex_line: str, bit_mask: int | None = None) -> int:
    words = hex_line.strip().split()
    val = 0
    for w in words:
        val = (val << 32) | int(w, 16)
    return (val & bit_mask) if bit_mask is not None else val


def read_blocks_file(filepath: str) -> bytes:
    """
    Lê plaintext_i.txt ou ciphertext_i.txt e retorna diretamente o fluxo
    contínuo de bytes correspondente aos blocos de 1645 bits.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    num_blocks = int(lines[0])
    if len(lines) - 1 != num_blocks:
        raise ValueError(f"{filepath}: esperado {num_blocks} blocos, encontrado {len(lines) - 1}.")

    bit_stream = 0
    for b in range(num_blocks):
        block = hex_words_to_int(lines[b + 1], MASK_1645)
        bit_stream |= block << (b * BLOCK_SIZE_BITS)

    total_bits = num_blocks * BLOCK_SIZE_BITS
    num_bytes = total_bits // 8
    bit_stream &= (1 << (num_bytes * 8)) - 1

    return bit_stream.to_bytes(num_bytes, byteorder="little")


def read_key_file(filepath: str) -> int:
    with open(filepath, "r", encoding="utf-8") as f:
        return hex_words_to_int(f.readline(), MASK_329)


def read_alphas_file(filepath: str, expected_blocks: int) -> list[list[int]]:
    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    blocks_alfas = []
    idx = 0

    for b in range(expected_blocks):
        header = f"=== BLOCK {b} ==="
        if lines[idx] != header:
            raise ValueError(f"{filepath}: esperado '{header}', encontrado '{lines[idx]}'.")
        idx += 1

        layer_alfas = []
        for layer in range(7):
            alpha_r = hex_words_to_int(lines[idx].split(":", 1)[1], MASK_63)
            idx += 1

            alpha_full = alpha_r
            for w in range(5):
                alpha_c_w = hex_words_to_int(lines[idx].split(":", 1)[1], MASK_329)
                alpha_full |= alpha_c_w << (63 + 329 * w)
                idx += 1

            layer_alfas.append(alpha_full & MASK_1708)

        blocks_alfas.append(layer_alfas)

    return blocks_alfas


def validate_stream(
    plaintext_path: str, 
    ciphertext_path: str, 
    alfas_path: str, 
    key_path: str
) -> None:
    plaintext = read_blocks_file(plaintext_path)
    expected_ciphertext = read_blocks_file(ciphertext_path)
    key = read_key_file(key_path)

    num_blocks = (len(plaintext) * 8 + BLOCK_SIZE_BITS - 1) // BLOCK_SIZE_BITS
    blocks_alfas = read_alphas_file(alfas_path, expected_blocks=num_blocks)

    expected_keystream = bytes(p ^ c for p, c in zip(plaintext, expected_ciphertext))

    fasta.generate_alfas = lambda nonce, counter, a=blocks_alfas: a[counter]

    actual_keystream = fasta.generate_keystream(
        key=key,
        nonce=0,
        num_bytes=len(plaintext),
        start_counter=0,
    )
    encoded_stream = fasta.fasta_encode(key=key, nonce=0, plaintext=plaintext)
    decoded_stream = fasta.fasta_encode(key=key, nonce=0, plaintext=expected_ciphertext)

    if (
        actual_keystream != expected_keystream
        or encoded_stream != expected_ciphertext
        or decoded_stream != plaintext
    ):
        print(f"keystream verification of {i} failed ({os.path.basename(plaintext_path)})")
        print(f"expected: {expected_keystream[:32].hex()}")
        print(f"actual  : {actual_keystream[:32].hex()}")
        return False

    return True


if __name__ == "__main__":
    plaintext_files = generate_plaintexts(8)
    for file in plaintext_files:
        blocos = read_plaintext_txt(file)
        print(f"{file} generated - ({len(blocos)} bloco(s) de 1645 bits)")

    ciphertext_files, alfas_files, key_files = generate_ciphertext_batch(plaintext_files)


    original_generate_alfas = fasta.generate_alfas
    passed = 0
    failed = 0
    for i, (plaintext_path, ciphertext_path, alfas_path, key_path) in enumerate(
        zip(plaintext_files, ciphertext_files, alfas_files, key_files)
    ):
        if validate_stream(plaintext_path, ciphertext_path, alfas_path, key_path):
            passed += 1
        else:
            failed += 1

    print(f"results: {passed}/{passed+failed} passed the test")
