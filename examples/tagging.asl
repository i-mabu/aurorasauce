# 🔐 長さを指定できるハッシュ（Phase 109：符号化とハッシュの拡充 7）
add note = "卵2個";
say count(hash_shake128(note));
say count(hash_shake256(note, 16));
say hash_shake128(note, 8);

# BLAKE2 の鍵付きハッシュと照合
say count(hmac_blake2s(note, "鍵"));
say count(hmac_blake2b(note, "鍵"));
say hmac_matches(
  note, "鍵", hmac_blake2s(note, "鍵"), "blake2s"
);

# Base45 との往復、形の検証、16 進数との相互変換
say encode_base45("卵");
say decode_base45("+0T14");
say is_valid_base45("+8D VD82EK4F.KEA2");
say is_valid_base45("卵");
say base45_to_hex("720WJC");
say hex_to_base45("00616263");

# Base62 との往復、形の検証、16 進数との相互変換
say encode_base62("卵");
say decode_base62("117dV");
say is_valid_base62("AAwf93rvy4aWQVw");
say is_valid_base62("卵!");
say base62_to_hex("0QmIN");
say hex_to_base62("00616263");

# 長すぎるバイト数の指定は受け止められる
try {
  say hash_shake128(note, 513);
} rescue {
  say "バイト数が範囲外です";
}
