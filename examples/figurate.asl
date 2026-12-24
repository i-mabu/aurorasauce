# 🔢 図形数と数列、分数とパーミル
# （Phase 101：整数と割合の拡充 6）

# 五角数・六角数・連続する 2 整数の積の判定
say is_pentagonal_number(12);
say is_pentagonal_number(13);
say is_hexagonal_number(15);
say is_pronic_number(20);

# 数列の値（五角数・六角数・リュカ数・ベル数・完全順列）
say pentagonal_number(4);
say hexagonal_number(4);
say lucas_number(10);
say bell_number(5);
say derangement_count(4);

# 分数の差と商と比較（約分した [分子, 分母] で返る）
say subtract_fractions(1, 2, 1, 3);
say divide_fractions(1, 2, 3, 4);
say compare_fractions(1, 3, 1, 2);

# 割合とパーミル（1000 分率）の変換
say percent_to_per_mille(12.5);
say per_mille_to_percent(125);

# 0 の分数で割ることはできず、
# try / rescue で受け止められる
try {
  say divide_fractions(1, 2, 0, 3);
} rescue problem {
  say "割れません";
}
