"""テスト用ファイル - アンチパターンを含む"""


def get_user_data(user_id):
    """ユーザーデータ取得（アンチパターン含む）"""
    user_data = fetch_from_db(user_id)

    # アンチパターン1: デフォルト値でエラーを隠蔽
    name = user_data.get("name", "Unknown User")

    # アンチパターン2: Noneチェック後のデフォルト値代入
    email = user_data.get("email")
    if not email:
        email = "no-email@example.com"

    # アンチパターン3: try-exceptでデフォルト値返却
    try:
        age = int(user_data["age"])
    except (KeyError, ValueError):
        age = 0  # デフォルト値で隠蔽

    return {"name": name, "email": email, "age": age}


def fetch_from_db(user_id):
    """ダミーのDB取得関数"""
    # 実際のDBアクセスの代わりにダミーデータ
    return {"id": user_id}
