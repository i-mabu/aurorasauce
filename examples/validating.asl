# 🔐 HMAC の方式追加と照合（Phase 87：符号化とハッシュの拡充 5）
add note = "卵2個";
say count(hmac_sha224(note, "鍵"));
say count(hmac_sha384(note, "鍵"));
say count(hmac_sha3_256(note, "鍵"));
say count(hmac_sha3_512(note, "鍵"));
say hmac_matches(note, "鍵", hmac_sha256(note, "鍵"));
say hmac_matches(
  note, "別の鍵", hmac_sha384(note, "鍵"), "sha384"
);

# Ascii85・Quoted-Printable と 16 進数の相互変換
say ascii85_to_hex("jc-Y");
say hex_to_ascii85("e58db5");
say quoted_printable_to_hex("=E5=8D=B5=20=3D");
say hex_to_quoted_printable("e58db5203d");
say is_valid_quoted_printable("=E5=8D=B5");
say is_valid_quoted_printable("=ZZ");

# Punycode との往復と、形の検証
say encode_punycode("卵");
say encode_punycode("münchen");
say decode_punycode("1lr");
say decode_punycode("mnchen-3ya");
say is_valid_punycode("1lr");
say is_valid_punycode("卵");

# 照合結果で分岐できる
if hmac_matches(note, "鍵", hmac_sha3_256(note, "鍵"), "sha3_256") {
  say "照合できました";
} else {
  say "照合できませんでした";
}
