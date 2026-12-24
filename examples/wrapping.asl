# 🔐 古い鍵付きハッシュ・チェックサム・符号化を試す（Phase 142：符号化とハッシュの拡充 10）

add memo = "foobar";
add key = "Jefe";

# 古い方式の鍵付きハッシュ（改ざん防止には使えない）
say hmac_md5(memo, key);
say hmac_sha1(memo, key);
say hmac_matches(memo, key, hmac_md5(memo, key), "md5");
say hmac_matches(memo, key, hmac_sha1(memo, key), "sha1");

# Jenkins・BKDR・CRC32C のチェックサム
say checksum_jenkins_32(memo);
say checksum_bkdr(memo);
say checksum_crc32c(memo);
say checksum_matches(memo, checksum_crc32c(memo), "crc32c");

# xxencode との往復・判定・16 進数変換
say encode_xx(memo);
say decode_xx(encode_xx(memo));
say is_valid_xx(encode_xx(memo));
say xx_to_hex(encode_xx(memo));
say hex_to_xx(encode_hex(memo));

# UTF-7 との往復・判定
say encode_utf7("卵と牛乳");
say decode_utf7(encode_utf7("卵と牛乳"));
say is_valid_utf7(encode_utf7("卵と牛乳"));

# 形の違う指定は try / rescue で受け止められる
try {
  say decode_utf7("+");
} rescue {
  say "UTF-7 の形ではありません";
}
