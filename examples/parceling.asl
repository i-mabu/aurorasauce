# 🔐 古いハッシュ・チェックサム・符号化を試す（Phase 131：符号化とハッシュの拡充 9）

add memo = "foobar";

# 古い方式のハッシュ（改ざん防止には使えない）
say hash_md5(memo);
say hash_sha1(memo);
say hash_matches(memo, hash_md5(memo), "md5");
say is_valid_hash(hash_sha1(memo), "sha1");

# FNV-1 と sdbm のチェックサム
say checksum_fnv1_32(memo);
say checksum_fnv1_64(memo);
say checksum_sdbm(memo);
say checksum_matches(memo, checksum_sdbm(memo), "sdbm");

# Base91 との往復・判定・16 進数変換
say encode_base91(memo);
say decode_base91(encode_base91(memo));
say is_valid_base91(encode_base91(memo));
say base91_to_hex(encode_base91(memo));
say hex_to_base91(encode_hex(memo));

# uuencode との往復・判定
say encode_uu(memo);
say decode_uu(encode_uu(memo));
say is_valid_uu(encode_uu(memo));

# 形の違う指定は try / rescue で受け止められる
try {
  say decode_base91("z");
} rescue {
  say "Base91 の形ではありません";
}
