# 環境変数のレッスン：台所の設定
# ASL_CHEF=オーロラ asl run examples/kitchen.asl のように実行する
add chef = env("ASL_CHEF", "見習い");
add servings = number(env("ASL_SERVINGS", "2"));

say "今日の担当は" + chef + "です";
say text(servings) + "人分を作ります";
say has_env("ASL_CHEF");
say env("ASL_NOT_SET");
