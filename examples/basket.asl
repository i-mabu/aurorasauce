# リストのレッスン：買い物かご
add basket = ["卵", "牛乳"];
push(basket, "小麦粉");
say basket;
say count(basket);

basket[1] = "豆乳";

add i = 0;
repeat count(basket) {
  say basket[i];
  i = i + 1;
}

say pop(basket);
say basket;
