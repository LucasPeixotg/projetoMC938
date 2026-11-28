import os
import random
import shutil
import subprocess

BLOCK_SIZE_BITS = 1645
MASK_1645 = (1 << BLOCK_SIZE_BITS) - 1
REFERENCE_DIR = "reference_implementation"
CIPHERTEXT_DIR = "ciphertexts"
ALPHAS_DIR = "alfas"
KEYS_DIR = "keys"

def format_block_to_52_words(block_int: int) -> str:
    """ convert 1645 bits to 52 32 bit words """
    block_int &= MASK_1645
    words = [(block_int >> (32 * j)) & 0xFFFFFFFF for j in range(51, -1, -1)]
    return " ".join(f"{w:08x}" for w in words) + " "


def generate_plaintexts(count: int, *, output_dir: str = "plaintexts", min_blocks: int = 1, max_blocks: int = 5, seed: int = 1234) -> list[str]:
    """ generate and save multiple plaintext.txt"""
    rng = random.Random(seed)
    os.makedirs(output_dir, exist_ok=True)
    generated_files = []

    for idx in range(count):
        num_blocks = rng.randint(min_blocks, max_blocks)
        filepath = os.path.join(output_dir, f"plaintext_{idx}.txt")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"{num_blocks}\n")
            for _ in range(num_blocks):
                # Gera um bloco aleatório de exatamente 1645 bits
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
        # words_hex[0] é v[51] e words_hex[51] é v[0]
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
    """
    os.makedirs(CIPHERTEXT_DIR, exist_ok=True)
    os.makedirs(ALPHAS_DIR, exist_ok=True)
    os.makedirs(KEYS_DIR, exist_ok=True)

    target_plaintext = os.path.join(REFERENCE_DIR, "originalPlaintext.txt")
    generated_ciphertext = os.path.join(REFERENCE_DIR, "ciphertext.txt")
    generated_alfas = os.path.join(REFERENCE_DIR, "alfas.txt")
    generated_key = os.path.join(REFERENCE_DIR, "key.txt")
    executable = os.path.join(".", "testProgram")

    for i, pt_path in enumerate(plaintext_files):
        shutil.copy2(pt_path, target_plaintext)

        subprocess.run([executable], cwd=REFERENCE_DIR, check=True)

        dest_ct = os.path.join(CIPHERTEXT_DIR, f"ciphertext_{i}.txt")
        shutil.move(generated_ciphertext, dest_ct)

        dest_alphas = os.path.join(ALPHAS_DIR, f"alphas_{i}.txt")
        shutil.move(generated_alfas, dest_alphas)

        if os.path.exists(generated_key):
            dest_key = os.path.join(KEYS_DIR, f"key_{i}.txt")
            shutil.move(generated_key, dest_key)

        print(f"[{i}] {pt_path} -> {dest_ct} | {dest_alphas}")


if __name__ == "__main__":
    plaintext_files = generate_plaintexts(8)
    for file in plaintext_files:
        blocos = read_plaintext_txt(file)
        print(f"{file} generated - ({len(blocos)} bloco(s) de 1645 bits)")

    generate_ciphertext_batch(plaintext_files)