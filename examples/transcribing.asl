# 🔐 HMAC の方式追加（Phase 98：符号化とハッシュの拡充 6）
add note = "卵2個";
say count(hmac_sha3_224(note, "鍵"));
say count(hmac_sha3_384(note, "鍵"));
say count(hmac_sha512_224(note, "鍵"));
say count(hmac_sha512_256(note, "鍵"));
say hmac_matches(
  note, "鍵", hmac_sha3_384(note, "鍵"), "sha3_384"
);

# Base58 との往復、形の検証、16 進数との相互変換
say encode_base58("卵");
say decode_base58("2L74g");
say is_valid_base58("StV1DL6CwTryKyV");
say is_valid_base58("0OIl");
say base58_to_hex("1ZiCa");
say hex_to_base58("00616263");

# Z85 との往復、形の検証、16 進数との相互変換
say encode_z85("卵a");
say decode_z85("<=cVR");
say is_valid_z85("vpA.S");
say is_valid_z85("#####");
say z85_to_hex("vpA.S");
say hex_to_z85("61626364");

# 4 バイトの倍数でない文字列は受け止められる
try {
  say encode_z85("卵");
} rescue {
  say "4バイトの倍数ではありません";
}
