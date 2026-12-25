# ファイル操作の拡充のレッスン：棚の整理
make_folder("shelf");
try {
    delete_file("shelf/shopping.txt");
} rescue problem {
    # 前回の実行で残っていなければそのまま進む
}
try {
    delete_file("shelf/memo.txt");
} rescue problem {
    # 前回の実行で残っていなければそのまま進む
}
write_file("shelf/egg.txt", "卵 2個");
write_file("memo.txt", "買い物メモ");
say list_files("shelf");
say copy_file("memo.txt", "shelf/memo.txt");
say rename_file("shelf/memo.txt", "shelf/shopping.txt");
say list_files("shelf");
say file_size("shelf/egg.txt");
say delete_file("memo.txt");
say file_exists("memo.txt");
try {
    delete_file("memo.txt");
} rescue problem {
    say "もう消えています";
}
