# ハッシュで文字列の指紋を作り、符号化で形を変えて戻す
add note = "卵 2個";
say hash_sha256(note);
say hash_sha256("卵 3個") == hash_sha256(note);

# Base64 と 16 進数は、戻すと元の文字列になる
add encoded = encode_base64(note);
say encoded;
say decode_base64(encoded);
say encode_hex("卵");
say decode_hex("e58db5");

# URL に書ける形へ変える（空白は %20）
add query = encode_url("卵 牛乳");
say query;
say decode_url(query);

# 形の違う文字列はエラーになり、try / rescue で受け止められる
try {
  say decode_base64("卵!!");
} rescue problem {
  say "その形は読めません";
}
