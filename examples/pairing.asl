# 🎲 組分けと分布を試す（Phase 67：乱数の拡充 4）
seed(42);
add members = ["あお", "そら", "うみ", "かぜ", "ほし"];

# 重み付きの順列、2 つずつの組、開始位置の回転
say weighted_order(members, [1, 2, 3, 2, 1]);
say random_pairs(members);
say random_rotation(members);

# 順序を保ちながら 2 つの並びを混ぜる
say random_interleave(["A", "B", "C"], ["1", "2"]);

# 候補ごとの回数と、合計が 1 になる割合
say random_multinomial(10, [0.2, 0.3, 0.5]);
say random_dirichlet([1, 2, 3]);

# t・カイ二乗・F・パレート・レイリー・ガンベル・
# ロジスティックの分布
say random_student_t(5);
say random_chi_squared(4);
say random_f_distribution(3, 10);
say random_pareto(2, 1);
say random_rayleigh(2);
say random_gumbel(0, 1);
say random_logistic(0, 1);

# 元のリストは変わらない
say members;

# 形の違う入力は try / rescue で受け止められる
try {
  say random_dirichlet([1, 0]);
} rescue problem {
  say "α は正の数値が必要です";
}
