# ハッシュとチェックサムで、同じ内容かどうかを確かめる
add note = "卵2個、牛乳3本";
say count(hash_sha384(note));
say checksum_crc32(note);
say checksum_adler32(note);
say hash_matches(note, hash_sha256(note));
say hash_matches("卵3個", hash_sha256(note));

# 符号化した形かどうかを、戻さずに確かめる
say is_valid_base64("5Y21");
say is_valid_base64("卵!!");
say is_valid_hex("e58db5");
say is_valid_hex("e58db");
say is_valid_url_encoded("%E5%8D%B5");
say is_valid_url_encoded("%E5%8D");

# URL に置ける Base64 と、形同士の変換
say encode_base64_url("卵?牛乳");
say decode_base64_url(encode_base64_url("卵?牛乳"));
say base64_to_hex("5Y21");
say hex_to_base64("e58db5");

# HTML の中で文字として表示される形との往復
say encode_html("<卵> & 牛乳");
say decode_html("&lt;卵&gt; &amp; 牛乳");

# 形の違うハッシュ値はエラーになり、try / rescue で受け止められる
try {
  say hash_matches(note, "abc");
} rescue problem {
  say "ハッシュ値の形が違います";
}
