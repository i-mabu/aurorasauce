# 🔐 切り詰めた SHA-512 と鍵付きハッシュ（Phase 76：符号化とハッシュの拡充 4）
add note = "卵2個";
say count(hash_sha512_224(note));
say count(hash_sha512_256(note));
say hash_sha512_256(note) == hash_sha256(note);
say hash_matches(note, hash_sha512_256(note), "sha512_256");
say is_valid_hash(hash_sha512_224(note), "sha512_224");
say count(hmac_sha256(note, "鍵"));
say hmac_sha256(note, "鍵") == hmac_sha256(note, "別の鍵");
say count(hmac_sha512(note, "鍵"));

# Ascii85 との往復と、形の検証
say encode_ascii85("卵");
say decode_ascii85("jc-Y");
say is_valid_ascii85("jc-Y");
say is_valid_ascii85("uuuuu");

# 16 進数との相互変換
say base32_hex_to_hex("SM6RA===");
say hex_to_base32_hex("e58db5");
say base85_to_hex("<&Cu");
say hex_to_base85("e58db5");

# Quoted-Printable との往復
say encode_quoted_printable("卵 =");
say decode_quoted_printable("=E5=8D=B5=20=3D");

# 空の鍵はエラーになり、try / rescue で受け止められる
try {
  say hmac_sha256(note, "");
} rescue problem {
  say "鍵が必要です";
}
