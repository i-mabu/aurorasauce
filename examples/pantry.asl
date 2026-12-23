# 辞書のレッスン：食材メモ
add pantry = {"卵": 2, "牛乳": 1};
say pantry;
say pantry["卵"];

pantry["小麦粉"] = 3;
pantry["卵"] = pantry["卵"] + 3;
say keys(pantry);
say values(pantry);
say has(pantry, "砂糖");
say count(pantry);

add ks = keys(pantry);
add i = 0;
repeat count(ks) {
  say ks[i] + "は" + text(pantry[ks[i]]) + "個";
  i = i + 1;
}

say remove(pantry, "牛乳");
say pantry + {"砂糖": 1};
say pantry;
