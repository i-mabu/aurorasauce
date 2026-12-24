# 🔐 符号化とチェックサムを試す（Phase 153：エンコーディングとハッシュの拡充 11）

add memo = "aurora";

# ELF・AP・JS のチェックサム
say checksum_elf(memo);
say checksum_ap(memo);
say checksum_js(memo);
say checksum_matches(memo, checksum_elf(memo), "elf");

# uuencode と 16 進数の相互変換
say uu_to_hex(encode_uu(memo));
say hex_to_uu("6175726f7261");

# シーザー暗号とアトバシュ暗号
say encode_caesar("Aurora Sauce!", 3);
say decode_caesar("Dxurud Vdxfh!", 3);
say encode_atbash("Aurora");
say decode_atbash("Zfiliz");

# モールス信号
say encode_morse("SOS aurora 123");
say decode_morse("... --- ... / .- ..- .-. --- .-. .-");
say is_valid_morse("... --- ...");

# Luhn チェック
say checksum_luhn("4242 4242 4242 4242");
say checksum_luhn("4242-4242-4242-4241");

# 形の違う指定は try / rescue で受け止められる
try {
  say encode_morse("卵");
} rescue {
  say "モールス信号にできない文字です";
}
