# 📚 レシピ集（Phase 10：ファイル分割）
# sharing.asl から import して使う。単独で実行しても何も表示しない。

add sugar = 100;

recipe double(amount) {
  serve amount * 2;
}

recipe greet(name) {
  serve "こんにちは、" + name;
}
