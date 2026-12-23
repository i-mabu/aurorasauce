# 🎲 抽選と分布を試す（Phase 45：乱数の拡充 2）
seed(42);
add prizes = ["金賞", "銀賞", "参加賞"];

# 重み付き・復元ありの抽選と、確率判定
say weighted_choice(prizes, [1, 2, 7]);
say random_choices(prizes, 5);
say random_chance(0.5);

# 正規・三角・指数・ポアソン・二項・幾何の分布
say random_normal(10, 2);
say random_triangular(0, 10, 2);
say random_exponential(3);
say random_poisson(4);
say random_binomial(10, 0.5);
say random_geometric(0.5);

# サイコロ、宝くじ式の抽選、ランダムウォーク
say roll_dice(3, 6);
say random_lottery(6, 43);
say random_walk(8);

# 元のリストは変わらない
say prizes;

# 形の違う入力は try / rescue で受け止められる
try {
  say weighted_choice(prizes, [1, 2]);
} rescue problem {
  say "重みの個数が合いません";
}
