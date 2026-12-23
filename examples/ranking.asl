# 並び替えの指定のレッスン：味見の順位
add scores = [80, 95, 70];
say sort(scores, "desc");
say scores;

add people = [
  {"名前": "牛乳", "点数": 80},
  {"名前": "卵", "点数": 95},
  {"名前": "小麦粉", "点数": 70}
];
add ranked = sort_by(people, "点数", "desc");
say ranked[0]["名前"];
say ranked[1]["名前"];
say ranked[2]["名前"];
say people[0]["名前"];
