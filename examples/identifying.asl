# 🔐 チェックサムと見間違えにくい符号化を試す（Phase 120：符号化とハッシュの拡充 8）
add note = "卵2個";
say checksum_fnv1a_32(note);
say checksum_fnv1a_64(note);
say checksum_djb2(note);
say checksum_matches(note, checksum_fnv1a_64(note), "fnv1a64");
say checksum_matches("卵3個", checksum_djb2(note), "djb2");

# Crockford Base32 との往復、形の検証、16 進数との相互変換
say encode_base32_crockford("卵");
say decode_base32_crockford("WP6VA");
say decode_base32_crockford("wp6-va");
say is_valid_base32_crockford("CSQPYRK1E8");
say is_valid_base32_crockford("卵!");
say base32_crockford_to_hex("01GP4RR");
say hex_to_base32_crockford("00616263");

# Base36 との往復、形の検証、16 進数との相互変換
say encode_base36("卵");
say decode_base36("8YG1H");
say is_valid_base36("5pzcszu7");
say is_valid_base36("卵!");
say base36_to_hex("03ssir");
say hex_to_base36("00616263");

# 使えない文字は受け止められる
try {
  say decode_base36("卵!");
} rescue {
  say "Base36 の形ではありません";
}
