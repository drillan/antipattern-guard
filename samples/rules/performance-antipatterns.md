# パフォーマンスアンチパターン

## 概要

パフォーマンスの問題を引き起こす一般的なアンチパターンを検出します。これらのパターンは、メモリリーク、CPU使用率の増加、応答時間の悪化などの問題を引き起こします。

## なぜこれがアンチパターンなのか

1. **メモリリーク**: 不要なオブジェクトの蓄積
2. **CPU使用率の増加**: 非効率なアルゴリズム
3. **ディスクI/O**: 不要なファイル操作
4. **ネットワーク**: 過剰なAPI呼び出し

## 検出パターン

### ❌ 悪い例: N+1問題

```python
def get_user_posts():
    users = User.all()
    result = []
    for user in users:
        # アンチパターン: N+1クエリ問題
        posts = Post.filter(user_id=user.id)
        result.append({
            'user': user.name,
            'posts': posts
        })
    return result

def process_items(item_ids):
    results = []
    for item_id in item_ids:
        # アンチパターン: 個別API呼び出し
        item = api_client.get_item(item_id)
        results.append(process_single_item(item))
    return results
```

### ❌ 悪い例: 非効率なループ

```python
def find_duplicates(items):
    duplicates = []
    for i, item in enumerate(items):
        for j, other_item in enumerate(items):
            if i != j and item == other_item:  # アンチパターン: O(n²)
                duplicates.append(item)
    return duplicates

def filter_large_list(items, criteria):
    # アンチパターン: 毎回全リストを走査
    result = []
    for criterion in criteria:
        for item in items:
            if item.matches(criterion):
                result.append(item)
    return result
```

### ❌ 悪い例: メモリ使用量の問題

```python
def load_large_file(file_path):
    # アンチパターン: 大きなファイルを一度にメモリに読み込み
    with open(file_path, 'r') as f:
        content = f.read()  # 全体をメモリに保持
    return content.split('\n')

def cache_all_data():
    # アンチパターン: 無制限キャッシュ
    cache = {}
    while True:
        data = fetch_data()
        cache[data.id] = data  # メモリリークの原因
```

### ❌ 悪い例: 不要な計算

```python
def calculate_stats(data):
    # アンチパターン: 毎回同じ計算を実行
    for item in data:
        expensive_calculation = complex_math_function(item.value)  # 重い計算
        if expensive_calculation > threshold:
            process_item(item)

def format_data(items):
    formatted = []
    for item in items:
        # アンチパターン: 同じ正規表現を毎回コンパイル
        pattern = re.compile(r'\d+')
        formatted.append(pattern.sub('X', item.text))
    return formatted
```

### ❌ 悪い例: 不適切なデータ構造

```python
def check_membership(item, large_list):
    # アンチパターン: リストでのメンバーシップ検査
    return item in large_list  # O(n)

def frequent_updates(data_list):
    # アンチパターン: リストの先頭への頻繁な挿入
    for item in new_items:
        data_list.insert(0, item)  # O(n)
```

## ✅ 正しい実装

### バッチ処理による最適化

```python
def get_user_posts():
    # 正しい: JOINまたはプリフェッチ
    users = User.select().prefetch(Post)
    result = []
    for user in users:
        result.append({
            'user': user.name,
            'posts': user.posts  # 既にプリフェッチ済み
        })
    return result

def process_items(item_ids):
    # 正しい: バッチAPI呼び出し
    items = api_client.get_items_batch(item_ids)
    return [process_single_item(item) for item in items]
```

### 効率的なアルゴリズム

```python
def find_duplicates(items):
    # 正しい: セットを使用してO(n)
    seen = set()
    duplicates = set()
    for item in items:
        if item in seen:
            duplicates.add(item)
        else:
            seen.add(item)
    return list(duplicates)

def filter_large_list(items, criteria):
    # 正しい: インデックスや効率的なデータ構造を使用
    criteria_set = set(criteria)
    return [item for item in items if item.key in criteria_set]
```

### メモリ効率的な処理

```python
def load_large_file(file_path):
    # 正しい: ジェネレータによるストリーミング処理
    with open(file_path, 'r') as f:
        for line in f:
            yield line.strip()

from collections import OrderedDict

class LRUCache:
    def __init__(self, max_size=1000):
        self.cache = OrderedDict()
        self.max_size = max_size

    def get(self, key):
        if key in self.cache:
            # 正しい: LRUによるキャッシュ管理
            self.cache.move_to_end(key)
            return self.cache[key]
        return None

    def put(self, key, value):
        if len(self.cache) >= self.max_size:
            self.cache.popitem(last=False)
        self.cache[key] = value
```

### 計算の最適化

```python
def calculate_stats(data):
    # 正しい: 計算結果をキャッシュ
    calculation_cache = {}
    for item in data:
        if item.value not in calculation_cache:
            calculation_cache[item.value] = complex_math_function(item.value)

        if calculation_cache[item.value] > threshold:
            process_item(item)

def format_data(items):
    # 正しい: 正規表現を一度だけコンパイル
    pattern = re.compile(r'\d+')
    return [pattern.sub('X', item.text) for item in items]
```

### 適切なデータ構造

```python
def check_membership(item, large_collection):
    # 正しい: セットによるO(1)検索
    large_set = set(large_collection)
    return item in large_set

from collections import deque

def frequent_updates():
    # 正しい: dequeによるO(1)挿入
    data_deque = deque()
    for item in new_items:
        data_deque.appendleft(item)
```

## 検出キーワード

以下のパターンを含むコードを重点的にチェック：

- N+1問題: `for` + database/API calls
- 非効率ループ: nested `for` loops, `in` with lists
- メモリリーク: unlimited cache, `read()` on large files
- 重複計算: `re.compile` in loops, expensive functions in loops
- 不適切なデータ構造: `list.insert(0)`, `item in large_list`

## パフォーマンス測定

```python
import time
import cProfile
from functools import wraps

def profile_performance(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} took {end - start:.4f} seconds")
        return result
    return wrapper
```

## 除外ケース

以下は正当なパターンのため除外：

1. **小さなデータセット**: 数十件程度のデータ
2. **一度だけの処理**: 初期化やセットアップ処理
3. **可読性優先**: パフォーマンスよりも可読性が重要な場合
4. **テストコード**: パフォーマンステスト以外のテスト

## 重要度

- **CRITICAL**: メモリリーク、無限ループ
- **HIGH**: O(n²)アルゴリズム、N+1問題
- **MEDIUM**: 非効率なデータ構造使用
- **LOW**: 軽微な最適化機会