# 方式の違うハッシュと、方式を指定した照合
add note = "卵2個";
say count(hash_sha224(note));
say count(hash_sha3_256(note));
say count(hash_sha3_512(note));
say hash_matches(note, hash_sha224(note), "sha224");
say hash_matches(note, hash_sha3_256(note), "sha3_256");
say hash_matches(note, hash_sha256(note), "sha3_256");

# チェックサムの照合（種類の省略時は CRC32）
say checksum_matches(note, checksum_crc32(note));
say checksum_matches(note, checksum_adler32(note), "adler32");
say checksum_matches("卵3個", checksum_crc32(note));

# Base32 との往復と、形の検証
say encode_base32("卵");
say decode_base32("4WG3K");
say is_valid_base32("MY======");
say is_valid_base32("MZ======");
say is_valid_base64_url("-_8");
say is_valid_base64_url("+/8=");

# Base64 の標準形・URL 用・16 進数の相互変換
say base64_to_base64_url("+/8=");
say base64_url_to_base64("-_8");
say hex_to_base64_url("fbff");
say base64_url_to_hex("-_8");

# 空白を + にするフォーム形式の URL 符号化
say encode_url_plus("卵 2個+牛乳");
say decode_url_plus("%E5%8D%B5+2%E5%80%8B%2B%E7%89%9B%E4%B9%B3");

# 形の違う方式名はエラーになり、try / rescue で受け止められる
try {
  say hash_matches(note, hash_sha256(note), "md5");
} rescue problem {
  say "方式の名前が違います";
}
