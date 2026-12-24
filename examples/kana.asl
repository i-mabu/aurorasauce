# 🔤 候補による検索・置き換えと、かなの変換
# （Phase 104：文字列の拡充 9）

# 候補のどれかが現れる位置と回数
say find_any("卵と牛乳と砂糖", ["牛乳", "砂糖"]);
say find_last_any("卵と牛乳と卵", ["牛乳", "卵"]);
say count_any("たまごたまご", ["たま", "たまご"]);

# 候補による置き換え・取り除き・分割
say replace_any("卵、牛乳、砂糖", ["、", "。"], "・");
say remove_any("卵、牛乳。", ["、", "。"]);
say split_any("卵,牛乳;砂糖", [",", ";"]);

# 指定した文字の取り除き
say trim_chars("***卵焼き***", "*");
say trim_left_chars("  卵焼き  ", " ");
say trim_right_chars("卵焼き...", ".");

# ひらがなとカタカナの変換と判定
say hiragana_to_katakana("たまごやき");
say katakana_to_hiragana("タマゴヤキ");
say is_hiragana("たまご");
say is_katakana("タマゴ");
say is_hiragana("卵");

# 空の候補は使えず、try / rescue で受け止められる
try {
  say find_any("卵", [""]);
} rescue problem {
  say "候補が空です";
}
