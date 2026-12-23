# 🔐 方式の違うハッシュと、形の検証（Phase 65：符号化とハッシュの拡充 3）
add note = "卵2個";
say count(hash_sha3_224(note));
say count(hash_sha3_384(note));
say count(hash_blake2s(note));
say count(hash_blake2b(note));
say hash_matches(note, hash_sha3_384(note), "sha3_384");
say hash_matches(note, hash_blake2s(note), "blake2s");
say is_valid_hash(hash_sha3_224(note));
say is_valid_hash(hash_sha3_224(note), "sha256");
say is_valid_hash("abc");

# Base85 と Base32hex との往復と、形の検証
say encode_base85("卵");
say decode_base85("<&Cu");
say is_valid_base85("<&Cu");
say is_valid_base85("W~");
say encode_base32_hex("卵");
say decode_base32_hex("SM6RA===");
say is_valid_base32_hex("co======");
say is_valid_base32_hex("cp======");

# Base32 と 16 進数の相互変換
say base32_to_hex("4WG3K===");
say hex_to_base32("e58db5");

# 形の違う方式名はエラーになり、try / rescue で受け止められる
try {
  say is_valid_hash(hash_sha256(note), "md5");
} rescue problem {
  say "方式の名前が違います";
}
