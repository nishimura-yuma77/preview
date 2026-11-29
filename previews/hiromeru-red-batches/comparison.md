# 業務バッチ別Redテスト差分
変更予定の確認。テスト・製品コードは未編集、収集・実行は未実施。対象コード15280dd、設計eda9f0b、以前のRed予定09d2558。

## ログイン
root 15280dd、設計 eda9f0b（7951d83..eda9f0b）固定。両loginのmarketer_id廃止、meのis_marketer表示契約、本人IDとロールIDの分離。共有認証・CSRF・ロールゲートを一次所有。既存の未変更契約は維持し、設計上の全必要単位と今回追加する単位を区別する。
集計：Backend確定分52本、画面確定分2ケース。未確定：Backend=true、画面=true。
- Red編集予定：backend/tests/integration/test_auth.py (既存)
- Red編集予定：backend/tests/unit/api/test_auth_dependencies.py (新規)
### login-api-marketer-normal POST /api/v1/auth/login：ログイン
予定：変更
根拠：docs/specs/features/auth/API.md:53,129-154 マーケターユーザーとしてログインする
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：旧予定と変更意図は一致。実在テストは旧marketer_idを要求する。
条件：registered、有効marketer、正しいパスワード
期待：200、user_id/email/csrf_token、marketer_idなし。本人に束縛したCookie/JWT
既存：backend/tests/integration/test_auth.py:283 test_マーケターログインに成功する_登録済みでパスワードが一致し有効なマーケターロールを持つ場合は200とログイン情報と認証およびCSRFのCookieを返す
User101/Marketer301を登録、メール大文字でlogin。288行がmarketer_id301を含む完全一致、165–172行でCookie/JWTと本人束縛も検証
旧予定：#1
変更：backend/tests/integration/test_auth.py:288の期待からmarketer_idを除去し、完全一致で不在を保証。Cookie/JWT/CSRFの既存検証を維持
編集先：backend/tests/integration/test_auth.py


### login-api-marketer-400 POST /auth/login：INVALID_ARGUMENT
予定：維持
根拠：docs/specs/features/auth/API.md:173 入力不備
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：旧案にはないが既存1メソッド3ケースで対応。仕様変更なし。
条件：JSON・型・必須項目不正
期待：400 INVALID_ARGUMENT
既存：backend/tests/integration/test_auth.py:292 test_マーケターログインは不正な入力を拒否する_JSONまたは型または必須項目が不正なら400とINVALID_ARGUMENTを返す
223–226行の3入力を実POSTし295行で400/codeを確認
旧予定：記載なし


### login-api-marketer-401 POST /auth/login：INVALID_CREDENTIALS
予定：維持
根拠：docs/specs/features/auth/API.md:174 認証失敗
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：旧案未収録の既存契約。
条件：メール不明、パスワード不一致、invited、suspended、ロールなし、無効
期待：同一401/code/文言、Cookieなし
既存：backend/tests/integration/test_auth.py:299 test_マーケターログインは認証失敗の理由を区別しない_本人確認またはマーケターロール確認に失敗した場合は同じ401とINVALID_CREDENTIALSを返しCookieを発行しない
227–240/258–263行の6条件。278–280行で同一文言とCookie不在
旧予定：記載なし


### login-api-marketer-403 POST /auth/login：CSRF_VALIDATION_FAILED
予定：維持
根拠：docs/specs/features/auth/API.md:175 Origin不正
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存で対応。
条件：許可外Origin
期待：403、Cookie発行なし
既存：backend/tests/integration/test_auth.py:305 test_マーケターログインは許可外Originを拒否する_許可リストにないOriginなら403とCSRF_VALIDATION_FAILEDを返しCookieを発行しない
306行で拒否Origin、308–309行で403/codeとCookie不在
旧予定：記載なし


### login-api-marketer-500 POST /auth/login：INTERNAL_ERROR
予定：維持
根拠：docs/specs/features/auth/API.md:177 内部DBエラー
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存で対応。
条件：本人照会のDB障害
期待：500、内部情報を公開エラーに含めない
既存：backend/tests/integration/test_auth.py:312 test_マーケターログインはDB障害の詳細を公開しない_本人情報の照会が失敗した場合は500とINTERNAL_ERRORを返す
fail_auth_query:195–210がSELECT usersへOperationalError。213–216が発火と詳細不在を確認
旧予定：記載なし


### login-api-admin-normal POST /api/v1/admin/auth/login：ログイン
予定：変更
根拠：docs/specs/features/auth/API.md:189,259-263 管理者ユーザーとしてログインする
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：旧案の修正意図と対応する既存がある。
条件：registered、有効admin、正しいパスワード
期待：200、user_id/email/is_admin=true/csrf_token、marketer_idなし
既存：backend/tests/integration/test_auth.py:318 test_管理者ログインに成功する_登録済みでパスワードが一致し有効な管理者ロールを持つ場合は200と管理者情報と認証およびCSRFのCookieを返す
319行でadminのみ、323行がmarketer_id:nullを期待。共通Cookie/JWT検証
旧予定：#2
変更：backend/tests/integration/test_auth.py:323のmarketer_id:nullを除去。user_id101/is_admin=trueとCookie完全一致を維持
編集先：backend/tests/integration/test_auth.py


### login-api-admin-400 POST /admin/auth/login：INVALID_ARGUMENT
予定：維持
根拠：docs/specs/features/auth/API.md:280 入力不備
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存で対応。
条件：JSON・型・必須項目不正
期待：400 INVALID_ARGUMENT
既存：backend/tests/integration/test_auth.py:327 test_管理者ログインは不正な入力を拒否する_JSONまたは型または必須項目が不正なら400とINVALID_ARGUMENTを返す
INVALID_INPUTの3ケースを実POSTし330行で応答確認
旧予定：記載なし


### login-api-admin-401 POST /admin/auth/login：INVALID_CREDENTIALS
予定：維持
根拠：docs/specs/features/auth/API.md:281 認証失敗
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存で対応。
条件：メール不明、パスワード不一致、invited、suspended、adminなし、無効
期待：同一401/code/文言、Cookieなし
既存：backend/tests/integration/test_auth.py:334 test_管理者ログインは認証失敗の理由を区別しない_本人確認または管理者ロール確認に失敗した場合は同じ401とINVALID_CREDENTIALSを返しCookieを発行しない
INVALID_LOGINの6条件、258–263行がadminを準備、337行で同一エラーとCookieなし
旧予定：記載なし


### login-api-admin-403 POST /admin/auth/login：CSRF_VALIDATION_FAILED
予定：維持
根拠：docs/specs/features/auth/API.md:282 Origin不正
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存で対応。
条件：許可外Origin
期待：403、Cookie発行なし
既存：backend/tests/integration/test_auth.py:340 test_管理者ログインは許可外Originを拒否する_許可リストにないOriginなら403とCSRF_VALIDATION_FAILEDを返しCookieを発行しない
341行拒否Origin、343–344行403/code/Cookieなし
旧予定：記載なし


### login-api-admin-500 POST /admin/auth/login：INTERNAL_ERROR
予定：維持
根拠：docs/specs/features/auth/API.md:284 内部DBエラー
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存で対応。
条件：本人照会DB障害
期待：500、内部情報なし
既存：backend/tests/integration/test_auth.py:347 test_管理者ログインはDB障害の詳細を公開しない_本人情報の照会が失敗した場合は500とINTERNAL_ERRORを返す
fail_auth_queryで失敗させ350行で500と詳細不在
旧予定：記載なし


### login-api-me-marketer GET /auth/me：マーケターログイン画面の確認
予定：変更
根拠：docs/specs/features/auth/API.md:296,360-372 マーケター入口の本人情報
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：旧予定の正常1本は正しい。R9の9ケース全積は設計が指定したケース数ではない。
条件：有効JWTで本人照合、任意の両ロール
期待：user_id/email/is_admin/is_marketer、両falseでも200、Browser認証Cookie更新
既存：backend/tests/integration/test_auth.py:353 test_meはマーケターログイン画面のログイン状態を返す_有効な認証Cookieとマーケターロールのみを持つ本人には200とマーケターIDとis_adminがfalseの本人情報と更新した認証Cookieを返す
marketerのみの1条件。175–182行の_assert_meがmarketer_id301とis_admin=falseを完全一致確認
旧予定：#3
変更：backend/tests/integration/test_auth.py:_assert_meと353行の名称/期待をis_marketer booleanへ変更。未保有・無効をfalse、有効をtrueとする条件を同じメソッドのパラメータとして検討し具体値/組合せは承認待ち。JWT更新検証を維持
編集先：backend/tests/integration/test_auth.py
未確定：パラメータの具体値/組合せは未承認。必要メソッド1本とケース数を区別する

### login-api-me-admin GET /auth/me：管理者ログイン画面の確認
予定：変更
根拠：docs/specs/features/auth/API.md:297,360-372 管理者入口の本人情報
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：正常1本は設計行に対応。旧R9全9条件の本数上の必須性はない。
条件：有効JWT、任意の両ロール
期待：user_id/email/is_admin/is_marketer、両falseでも200、Cookie更新
既存：backend/tests/integration/test_auth.py:362 test_meは管理者ログイン画面のログイン状態を返す_有効な認証Cookieと管理者ロールのみを持つ本人には200とmarketer_idがnullでis_adminがtrueの本人情報と更新した認証Cookieを返す
adminのみの1条件。368行でmarketer_id:null/is_admin=trueとJWT更新を確認
旧予定：#4
変更：backend/tests/integration/test_auth.py:362の名称と368/_assert_meを新boolean契約へ更新。ロール状態の具体的組合せは承認時に決定
編集先：backend/tests/integration/test_auth.py
未確定：パラメータの具体値/組合せは未承認

### login-api-me-401 GET /auth/me：UNAUTHENTICATED
予定：維持
根拠：docs/specs/features/auth/API.md:387 本人認証失敗
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存7ケースを維持。
条件：Cookieなし、JWT不正/期限切れ、本人なし、invited/suspended、世代不一致
期待：401、両Cookie削除
既存：backend/tests/integration/test_auth.py:372 test_meは本人認証に失敗した要求を拒否する_Cookie欠落またはJWT不正または本人照合失敗なら401とUNAUTHENTICATEDと削除Cookieを返す
INVALID_SESSION:241–255と266–275の7条件。377–378行エラーと削除Cookie
旧予定：記載なし


### login-api-me-500 GET /auth/me：INTERNAL_ERROR
予定：維持
根拠：docs/specs/features/auth/API.md:388 内部DBエラー
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存で対応。
条件：JWTは有効、DB照会失敗
期待：500、内部情報なし
既存：backend/tests/integration/test_auth.py:381 test_meはDB障害の詳細を公開しない_有効なJWTで本人情報の照会が失敗した場合は500とINTERNAL_ERRORを返す
382行JWT設定、fail_auth_queryの発火と500を386行で確認
旧予定：記載なし


### login-api-csrf-lost POST /auth/csrf：Tokenの復旧
予定：維持
根拠：docs/specs/features/auth/API.md:400,468-470 Tokenの復旧
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：旧案なしでも既存維持。
条件：有効JWT、CSRF Cookieなし
期待：200、本人束縛TokenとCookie、no-store
既存：backend/tests/integration/test_auth.py:389 test_csrfは失ったTokenを再発行する_有効な認証CookieがありCSRFのCookieがない場合は200と新しいTokenと同じ値のCookieを返す
390–395行、_assert_csrf:185–192でno-store/Cookie/本人束縛
旧予定：記載なし


### login-api-csrf-recovery POST /auth/csrf：CSRFエラーからの復旧
予定：維持
根拠：docs/specs/features/auth/API.md:401 CSRFエラーからの復旧
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：復旧先会話APIの準備依存はあるが契約変更なし。
条件：状態変更APIのCSRF拒否後
期待：新Tokenで元操作を再実行できる
既存：backend/tests/integration/test_auth.py:398 test_csrfはCSRFエラーから復旧できるTokenを発行する_状態変更APIでCSRF検証に失敗した後に有効な認証Cookieで要求すると200と元の操作に使える新しいTokenを返す
404行UPDATE拒否、405行再発行、410–411行同じUPDATE再送201。旧Tokenとの差も確認
旧予定：記載なし


### login-api-csrf-no-role POST /auth/csrf：ロールなしでの復旧
予定：維持
根拠：docs/specs/features/auth/API.md:402 ロールなしでの復旧
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：csrf_protected単体とは別のAPI正常行。既存維持。
条件：registered、両ロールなし、有効JWT
期待：200、本人ID束縛Token
既存：backend/tests/integration/test_auth.py:414 test_csrfはロールなしでも本人に束縛したTokenを発行する_登録済みで有効な認証Cookieを持ち両ロールを保有しない場合は200と本人IDに束縛したTokenを返す
415行ロールなし_seed_user、416行JWT、420行でToken/本人束縛/no-store
旧予定：記載なし


### login-api-csrf-401 POST /auth/csrf：UNAUTHENTICATED
予定：維持
根拠：docs/specs/features/auth/API.md:487 本人認証失敗
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存維持。
条件：Cookie欠落、JWT不正/期限切れ、本人なし/状態不正/世代不一致
期待：401、両Cookie削除
既存：backend/tests/integration/test_auth.py:424 test_csrfは本人認証に失敗した要求を拒否する_Cookie欠落またはJWT不正または本人照合失敗なら401とUNAUTHENTICATEDと削除Cookieを返す
INVALID_SESSIONの7条件、429–430行エラーと削除Cookie
旧予定：記載なし


### login-api-csrf-403 POST /auth/csrf：CSRF_VALIDATION_FAILED
予定：維持
根拠：docs/specs/features/auth/API.md:488 Origin不正
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存維持。
条件：有効JWT、許可外Origin
期待：403、CSRF Token発行なし
既存：backend/tests/integration/test_auth.py:433 test_csrfは許可外OriginへのToken発行を拒否する_有効な認証Cookieがあっても許可リストにないOriginなら403とCSRF_VALIDATION_FAILEDを返しTokenを発行しない
434–437行準備と要求、439–440行403とCSRF Cookie不在
旧予定：記載なし


### login-api-csrf-500 POST /auth/csrf：INTERNAL_ERROR
予定：維持
根拠：docs/specs/features/auth/API.md:489 内部DBエラー
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存維持。
条件：本人照会DB障害
期待：500、内部情報なし
既存：backend/tests/integration/test_auth.py:443 test_csrfはDB障害の詳細を公開しない_有効なJWTで本人情報の照会が失敗した場合は500とINTERNAL_ERRORを返す
444行JWT設定、448行fail_auth_queryの発火と500を確認
旧予定：記載なし


### login-api-logout-cookie POST /auth/logout：ログアウト
予定：維持
根拠：docs/specs/features/auth/API.md:501,525-526,552-553 Cookieありのログアウト
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：テスト名のCookie契約と一致。世代保持は未変更仕様であり追加を無条件要求しない。
条件：許可Origin、両Cookieあり
期待：200、data:null、両Cookie Max-Age=0、認証世代保持
既存：backend/tests/integration/test_auth.py:451 test_ログアウトはブラウザーの認証とCSRFのCookieを削除する_許可Originから両Cookie付きで要求すると200とMaxAgeが0の両Cookieを返す
452–459行Cookie付き要求と削除。DB本人は作らず、世代保持の永続化assertはない
旧予定：記載なし


### login-api-logout-anonymous POST /auth/logout：未ログイン
予定：維持
根拠：docs/specs/features/auth/API.md:502 未ログインでの呼び出し
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：既存維持。
条件：許可Origin、Cookieなし
期待：同じ200と両削除Cookie
既存：backend/tests/integration/test_auth.py:462 test_ログアウトは未ログインでも成功する_許可OriginからCookieなしで要求しても200とMaxAgeが0の両Cookieを返す
463–467行でCookieなし要求、完全応答と両Cookie削除
旧予定：記載なし


### login-api-logout-403 POST /auth/logout：CSRF_VALIDATION_FAILED
予定：維持
根拠：docs/specs/features/auth/API.md:570 Origin不正
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：既存維持。
条件：許可外Origin
期待：403、ログアウト拒否
既存：backend/tests/integration/test_auth.py:470 test_ログアウトは許可外Originを拒否する_許可リストにないOriginなら403とCSRF_VALIDATION_FAILEDを返し削除Cookieを発行しない
471–474行で403/codeと削除Cookieなし
旧予定：記載なし


### login-api-waf 両login：WAF 429
予定：範囲外
根拠：docs/specs/features/auth/API.md:176,283 WAFログイン試行制限
規則：Backend §14.1/14.2：設計が定めるアプリの明示的実装だけを検証
単位：独立追加の導出なし
差分：ASGITransportはWAFを通らず、アプリへ429を捏造して追加する根拠はない。Frontendの429案内は別途画面設計待ち。
条件：WAFでの回数制限
期待：アプリの共通エラー外形を保証しない
旧予定：記載なし


### login-service-login-normal AuthService.login：正常
予定：維持
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:35-82 login正常
規則：Backend §14.2：公開method正常1本
単位：Backend：1本
差分：旧案が落とした既存契約。管理者入口を別正常methodへ増やさない。
条件：正規化前メール、registered、有効入口ロール、パスワード一致
期待：LoginResult、本人101とロール301の分離、認証世代2
既存：backend/tests/unit/services/test_auth_service.py:69 test_loginはマーケターとして認証する_登録済みでパスワードが一致し有効なマーケターロールを持つ場合はLoginResultを返す
36–62行のMagicMock session/repositoryとverify、72行空白+大文字、74–80行戻り値/世代/ID/正規化メール照会
旧予定：記載なし


### login-service-login-app AuthService.login：AppError
予定：判断待ち
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:88-93 loginの業務エラー
規則：Backend §14.2＋依頼：公開methodごと物理例外型1本
単位：Backend：1本
差分：例外条件ごと6methodへ既存分割。設計単位はAppError型1method。今回の認証仕様は不変。
条件：本人なし、パスワード不一致、invited、suspended、入口ロールなし、無効
期待：AppError INVALID_CREDENTIALS。本人なし/ハッシュなしはダミー照合
既存：backend/tests/unit/services/test_auth_service.py:83 test_loginは存在しない本人の認証を拒否する_入力したメールに対応する本人がいない場合はINVALID_CREDENTIALSを送出する
repository既定None、AppError/codeとverify(PASSWORD,None)を確認
既存：backend/tests/unit/services/test_auth_service.py:91 test_loginはパスワード不一致を拒否する_登録済み本人の保存済みハッシュに入力パスワードが一致しない場合はINVALID_CREDENTIALSを送出する
保存HASH、wrong-password入力、AppError/code
既存：backend/tests/unit/services/test_auth_service.py:100 test_loginは招待中の本人の認証を拒否する_本人の状態がinvitedでパスワードハッシュが未設定ならINVALID_CREDENTIALSを送出する
invited/None hash、AppError/codeとダミー照合
既存：backend/tests/unit/services/test_auth_service.py:110 test_loginは利用停止中の本人の認証を拒否する_本人の状態がsuspendedなら保存済みパスワードが一致してもINVALID_CREDENTIALSを送出する
suspended/HASH、正しいPASSWORD、AppError/code
既存：backend/tests/unit/services/test_auth_service.py:119 test_loginは入口に必要なロールの未保有を拒否する_required_roleがmarketerで登録済み本人にマーケターロールがなければINVALID_CREDENTIALSを送出する
enabled=None、registered/正しいpassword、AppError/code
既存：backend/tests/unit/services/test_auth_service.py:128 test_loginは入口に必要なロールの無効化を拒否する_required_roleがmarketerで登録済み本人のマーケターロールが無効ならINVALID_CREDENTIALSを送出する
enabled=False、AppError/code
旧予定：記載なし
変更：整理承認時にbackend/tests/unit/services/test_auth_service.py:83/91/100/110/119/128を1methodへパラメータ化統合。既存の条件とダミー照合assertを保持する候補
編集先：backend/tests/unit/services/test_auth_service.py
未確定：未変更契約の既存整理を今回含めるか要承認。新Redの必須追加とは扱わない

### login-service-login-sql AuthService.login：SQLAlchemyError
予定：判断待ち
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:60-62,94-95 login DB操作失敗
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：同型を発生箇所で2methodへ分割。session終了assertはない。
条件：参照セッション生成失敗、本人照会失敗
期待：同じSQLAlchemyError伝播、開始済みTxはrollbackして終了
既存：backend/tests/unit/services/test_auth_service.py:137 test_loginは参照セッション生成の失敗を伝播する_セッションファクトリがSQLAlchemyErrorを送出した場合は同じ例外を送出する
factory.side_effect=expected、144行同一例外
既存：backend/tests/unit/services/test_auth_service.py:147 test_loginは本人情報取得の失敗を伝播する_本人の照会がSQLAlchemyErrorを送出した場合は参照トランザクションをロールバックして同じ例外を送出する
find_login_target失敗、154–155行同一例外とrollback。rollback自体はfixture41–49のtransaction Fakeが実施
旧予定：記載なし
変更：整理承認時に137/147行を同型例外1methodへ統合。発生箇所ごとのrollback条件を保持しsession終了の保証範囲を確認
編集先：backend/tests/unit/services/test_auth_service.py
未確定：未変更仕様の既存整理の範囲確認

### login-service-auth-normal AuthService.authenticate：正常
予定：維持
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:97-152 authenticate正常
規則：Backend §14.2：公開method正常1本
単位：Backend：1本
差分：本人IDの意味変更に既存が対応。
条件：本人registered、世代一致、両ロールなしも許容
期待：本人情報と任意の有効ロール、user.idで本人識別
既存：backend/tests/unit/services/test_auth_service.py:158 test_authenticateはロールなしでも本人を認証する_登録済みで認証世代が一致し両ロールが未保有なら本人情報と両ロールがNoneのAuthenticatedUserを返す
get_auth_userがロールなし本人101/世代2、163–166行本人と両None/照会引数
旧予定：記載なし


### login-service-auth-app AuthService.authenticate：AppError
予定：判断待ち
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:158-161 authenticate業務エラー
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：同型4methodを設計上は1methodへ。
条件：本人なし、invited、suspended、世代不一致
期待：AppError UNAUTHENTICATED
既存：backend/tests/unit/services/test_auth_service.py:169 test_authenticateは存在しない本人を拒否する_user_idに対応する本人がいない場合はUNAUTHENTICATEDを送出する
get_auth_user既定None、AppError/code
既存：backend/tests/unit/services/test_auth_service.py:176 test_authenticateは招待中の本人を拒否する_認証世代が一致しても本人の状態がinvitedならUNAUTHENTICATEDを送出する
invited/世代2、AppError/code
既存：backend/tests/unit/services/test_auth_service.py:185 test_authenticateは利用停止中の本人を拒否する_認証世代が一致しても本人の状態がsuspendedならUNAUTHENTICATEDを送出する
suspended/世代2、AppError/code
既存：backend/tests/unit/services/test_auth_service.py:194 test_authenticateは認証世代不一致を拒否する_登録済み本人のDBの認証世代が2でJWTの認証世代が1ならUNAUTHENTICATEDを送出する
DB2へJWT1、AppError/code
旧予定：記載なし
変更：整理承認時に169/176/185/194行を1methodへ統合する候補。条件とcodeを保持
編集先：backend/tests/unit/services/test_auth_service.py
未確定：未変更契約の整理を今回含めるか未承認

### login-service-auth-sql AuthService.authenticate：SQLAlchemyError
予定：判断待ち
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:113-115,162-163 authenticate DB操作失敗
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：同型2method。session終了を直接検証するassertはない。
条件：参照開始失敗、本人照会失敗
期待：同一SQLAlchemyError、開始済みTx rollback/終了
既存：backend/tests/unit/services/test_auth_service.py:203 test_authenticateは参照セッション生成の失敗を伝播する_セッションファクトリがSQLAlchemyErrorを送出した場合は同じ例外を送出する
factory失敗、210行同一例外
既存：backend/tests/unit/services/test_auth_service.py:213 test_authenticateは本人情報取得の失敗を伝播する_本人の照会がSQLAlchemyErrorを送出した場合は参照トランザクションをロールバックして同じ例外を送出する
repository失敗、220–221行同一例外/rollback、fixtureがrollbackを実施
旧予定：記載なし
変更：整理承認時に203/213行を1methodへ統合する候補。開始済み/開始前の条件別assertを保持
編集先：backend/tests/unit/services/test_auth_service.py
未確定：未変更契約の整理範囲確認

### login-service-admin-normal AuthService.require_admin：正常
予定：維持
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:165-188 管理者認可
規則：Backend §14.2：公開method正常1本
単位：Backend：1本
差分：既存維持。
条件：current_user.adminあり
期待：同一AdminInfo、再照会なし
既存：backend/tests/unit/services/test_auth_service.py:228 test_require_adminは取得済みの管理者情報で認可する_current_userのadminにAdminInfoがあればそのAdminInfoを返す
Admin401/company201/responsible、234行is info、235行factory未呼出し
旧予定：記載なし


### login-service-admin-app AuthService.require_admin：AppError
予定：維持
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:194 管理者情報なし
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：既存維持。
条件：admin=None
期待：AppError ADMIN_FORBIDDEN、再照会なし
既存：backend/tests/unit/services/test_auth_service.py:238 test_require_adminは管理者情報のない本人を拒否する_current_userのadminがNoneならADMIN_FORBIDDENを送出する
239行両ロールNone、241–245行AppError/code/factory未呼出し
旧予定：記載なし


### login-service-marketer-normal AuthService.require_marketer：正常
予定：維持
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:196-219 マーケター認可
規則：Backend §14.2：公開method正常1本
単位：Backend：1本
差分：既存維持。
条件：current_user.marketerあり
期待：同一MarketerInfo、再照会なし
既存：backend/tests/unit/services/test_auth_service.py:248 test_require_marketerは取得済みのマーケター情報で認可する_current_userのmarketerにMarketerInfoがあればそのMarketerInfoを返す
Marketer301/company201、254行is info、255行factory未呼出し
旧予定：記載なし


### login-service-marketer-app AuthService.require_marketer：AppError
予定：維持
根拠：docs/specs/features/auth/modules/AUTH_SERVICE.md:225 マーケター情報なし
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：既存維持。
条件：marketer=None
期待：AppError MARKETER_FORBIDDEN、再照会なし
既存：backend/tests/unit/services/test_auth_service.py:258 test_require_marketerはマーケター情報のない本人を拒否する_current_userのmarketerがNoneならMARKETER_FORBIDDENを送出する
259行両None、261–265行AppError/code/factory未呼出し
旧予定：記載なし


### login-deps-origin-normal verify_origin：正常
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:42-66 許可Origin/Referer
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：API成功経由はあるが専用公開関数単体は未発見。仕様変更なし。
条件：Origin優先、省略時Referer、正規化後許可先一致
期待：None、認証/ロール/CSRF Tokenを要求しない
旧予定：記載なし
変更：追加を今回含める承認時のみbackend/tests/unit/api/test_auth_dependencies.pyへ関数単体1本。Request/ctxをFakeにし実DBなし
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：既存不足の補完範囲を判断。旧予定の欠落だけで追加しない

### login-deps-origin-app verify_origin：AppError
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:72-75 Origin拒否
規則：Backend §14.2：公開関数ごと物理例外型1本
単位：Backend：1本
差分：API Origin拒否テストは専用単体の代替に数えない。未変更契約。
条件：両Header欠落、使用Header null/不正、許可先不一致
期待：AppError CSRF_VALIDATION_FAILED、不正OriginをRefererで救済しない
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyへAppError1本。条件の具体値は未決定
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：既存不足の補完範囲確認

### login-deps-auth-normal authenticated：正常
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:77-108 本人照合とCookie再発行
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：me APIがJWTの一部を実検証するが直接単体未発見。既存実装34–45行は本人IDを使用。
条件：有効HS256 JWT、本人ID/世代/初回日時、ロール0件も許容
期待：AuthServiceへ本人ID/世代、同じ本人情報、要求内の再発行候補、iat更新/絶対期限保持
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyでAuthServiceをMock、固定時計/署名鍵/Requestで正常1本。JWT内部補助の個別増設はしない
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：未変更契約の不足補完の範囲確認

### login-deps-auth-app authenticated：AppError
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:114-117 本人認証拒否
規則：Backend §14.2：公開関数ごと物理例外型1本
単位：Backend：1本
差分：直接単体なし。AppError条件別でmethodを増やさない。
条件：Cookieなし、期限切れ、JWT検証不成立、AuthService本人拒否
期待：AppError UNAUTHENTICATED伝播、再発行候補なし。削除Cookie HTTP結果はAPI既存で確認
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyにAppError1本。条件と期待をパラメータ化する具体値は未承認
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：未変更契約の不足補完範囲確認

### login-deps-auth-sql authenticated：SQLAlchemyError
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:118 本人照合DB障害
規則：Backend §14.2：公開関数ごと物理例外型1本
単位：Backend：1本
差分：API500の検証はあるが関数境界の型/同一性は直接単体なし。
条件：AuthService本人照合DB障害
期待：同一SQLAlchemyError、UNAUTHENTICATEDへ変換しない
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyでAuthService.authenticateへSQLAlchemyError注入
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：未変更契約の不足補完範囲確認

### login-deps-csrf-normal csrf_protected：正常
予定：追加
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:120-147 本人に束縛したCSRF
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：deps.py:62は旧AuthContext/marketer依存。core CSRF helper既存は公開依存の戻り値/ロール不要を検証しない。
条件：本人認証成功、許可Origin、本人ID署名Cookie/Header一致、ロール不要
期待：同じAuthenticatedUserを返す
旧予定：#5
変更：backend/tests/unit/api/test_auth_dependencies.py（新規）へ正常1本。本人101/ロール301を混同しないFake本人情報と署名Token、ロールなしの要件を入力とassertへ対応。具体fixtureは承認時に確定
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：具体名/fixtureの承認待ち。収集準備未解決

### login-deps-csrf-app csrf_protected：AppError
予定：追加
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:153-157 CSRF拒否
規則：Backend §14.2：公開関数ごと物理例外型1本
単位：Backend：1本
差分：旧案の1method単位は適切。旧6パラメータの具体値/組合せは必須件数として固定しない。
条件：Origin拒否、Cookie欠落、Header欠落、不一致、本人束縛署名不正
期待：AppError CSRF_VALIDATION_FAILED、Originエラーは伝播
旧予定：#6
変更：backend/tests/unit/api/test_auth_dependencies.pyへAppError型1本。Origin/Tokenの条件は同method内で入力違いとして設計行へ対応させる。非公開_validate_csrf個別テストは追加しない
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：具体パラメータ/fixture承認待ち。収集準備未解決

### login-deps-admin-reader-normal admin_reader：正常
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:159-182 管理者参照ゲート
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：require_admin既存単体は別公開methodであり代替しない。既存実装80–83行に仕様変更なし。
条件：取得済みadminあり
期待：AuthService.require_adminへ渡し、同じAuthenticatedUserを返す
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyへ正常1本
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：未変更契約の不足補完範囲確認

### login-deps-admin-reader-app admin_reader：AppError
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:188 管理者参照拒否
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：既存admin APIの403と単体の境界を区別。未変更仕様。
条件：AuthServiceがadmin利用拒否
期待：同じAppError ADMIN_FORBIDDEN伝播
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyへAppError1本
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：未変更契約の不足補完範囲確認

### login-deps-admin-writer-normal admin_writer：正常
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:190-213 CSRF通過後の管理者更新
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：直接単体なし。deps.py:92–96は既存の同責務。
条件：本人認証/CSRF通過、adminあり
期待：取得済み本人を認可し同じ値を返す
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyへ正常1本。依存分割への接続整理を本バッチへ含める範囲も確認
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：既存未変更契約を今回補完するか確認

### login-deps-admin-writer-app admin_writer：AppError
予定：判断待ち
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:219 管理者更新拒否
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：直接単体なし。CSRFとroleを同型例外の別methodへ増やさない。
条件：CSRF成功後AuthServiceがadmin利用拒否
期待：AppError ADMIN_FORBIDDEN伝播
旧予定：記載なし
変更：承認時のみbackend/tests/unit/api/test_auth_dependencies.pyへAppError1本
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：既存不足の補完範囲確認

### login-deps-marketer-reader-normal marketer_reader：正常
予定：追加
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:221-244 本人と所属を共有する参照ゲート
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：実装86–89行は存在する。旧案の追加先test_auth_dependencies.pyは現HEADに存在しない。
条件：取得済み有効marketer、本人IDとrole IDは別
期待：require_marketerに同本人を渡す、同じAuthenticatedUser、本人user.id/企業marketer.company_id
旧予定：#7
変更：backend/tests/unit/api/test_auth_dependencies.pyへ正常1本。Fake取得済み本人とroleを渡し、同一性と認可委譲を確認。再照会を要求しない
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：具体名/fixtureの承認待ち

### login-deps-marketer-reader-app marketer_reader：AppError
予定：追加
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:250 マーケター参照拒否
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：旧案と1型1本は一致。Serviceの258行とは境界が異なる。
条件：AuthServiceがmarketer利用拒否
期待：AppError MARKETER_FORBIDDEN伝播
旧予定：#8
変更：backend/tests/unit/api/test_auth_dependencies.pyへAppError1本。認可委譲先をFakeにして同じ拒否の伝播を確認
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：具体名/fixtureの承認待ち

### login-deps-marketer-writer-normal marketer_writer：正常
予定：追加
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:252-275 CSRF通過後のマーケター更新
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：公開関数自体が現deps.pyに存在しない。legacy csrf_protected正常で代替しない。
条件：本人認証/CSRF通過、有効marketer
期待：取得済み本人で認可、同じAuthenticatedUser、本人と企業を分離
旧予定：#9
変更：backend/tests/unit/api/test_auth_dependencies.pyへ正常1本。CSRF依存の成功済み本人を受け取り認可委譲と同一性を確認。順序のHTTP接続は利用側APIの既存/変更テストと対応
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：具体名/fixtureの承認待ち。収集環境失敗をRedへ混同しない

### login-deps-marketer-writer-app marketer_writer：AppError
予定：追加
根拠：docs/specs/modules/api/AUTH_DEPENDENCIES.md:281 マーケター更新拒否
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：旧案単位と一致。Origin/CSRFの別型扱いでAppErrorを増やさない。
条件：CSRF成功後、AuthServiceがmarketer利用拒否
期待：AppError MARKETER_FORBIDDEN伝播
旧予定：#10
変更：backend/tests/unit/api/test_auth_dependencies.pyへAppError1本。正常CSRFの前提とrole拒否を再現
編集先：backend/tests/unit/api/test_auth_dependencies.py
未確定：具体名/fixtureの承認待ち

### login-identity-find-normal IdentityRepository.find_login_target：正常
予定：判断待ち
根拠：docs/specs/modules/IDENTITY_REPOSITORY.md:38-90 メールによる本人照会
規則：Backend §14.2：公開method正常1本
単位：Backend：1本
差分：既存の専用Repository単体は未発見。旧identity予定12–14は別の初期登録。実装98–103行はすでに本人/両ロール照会。
条件：正規化メール、本人/任意両ロール、本人なし
期待：ハッシュを含むtupleまたはNone。無効ロールや状態で除外しない。変更不能DTO
旧予定：記載なし
変更：範囲承認時のみbackend/tests/unit/repositories/test_identity_repository.py（新規）へ正常1本。AsyncSessionをFake、返却DTO/ハッシュと照会委譲を検証。SQL文字列固定は行わない
編集先：backend/tests/unit/repositories/test_identity_repository.py
未確定：未変更の本人照会を今回補完するか確認。具体的パラメータ未確定

### login-identity-find-sql IdentityRepository.find_login_target：SQLAlchemyError
予定：判断待ち
根拠：docs/specs/modules/IDENTITY_REPOSITORY.md:96 ログイン照会DB障害
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：API500/Service DB伝播はRepository直接単体の代替に数えない。
条件：照会失敗
期待：同一SQLAlchemyError伝播
旧予定：記載なし
変更：範囲承認時のみbackend/tests/unit/repositories/test_identity_repository.pyへDB Fake失敗の1本
編集先：backend/tests/unit/repositories/test_identity_repository.py
未確定：未変更契約の不足補完範囲確認

### login-identity-get-normal IdentityRepository.get_auth_user：正常
予定：判断待ち
根拠：docs/specs/modules/IDENTITY_REPOSITORY.md:98-125 IDによる本人照会
規則：Backend §14.2：公開method正常1本
単位：Backend：1本
差分：専用単体未発見。実装105–108行の本人ID照会は維持対象。
条件：users.id、任意の両ロール、本人なし
期待：IdentityRecordまたはNone。passwordは取得/返却から除外、本人状態/role有効性で除外しない
旧予定：記載なし
変更：範囲承認時のみbackend/tests/unit/repositories/test_identity_repository.pyへ正常1本。DB依存FakeでDTOと本人ID引数/ハッシュ除外の委譲契約を確認。実SQL動作を証明したとは扱わない
編集先：backend/tests/unit/repositories/test_identity_repository.py
未確定：未変更契約の不足補完範囲確認、具体fixture未確定

### login-identity-get-sql IdentityRepository.get_auth_user：SQLAlchemyError
予定：判断待ち
根拠：docs/specs/modules/IDENTITY_REPOSITORY.md:131 本人照会DB障害
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：専用単体未発見。
条件：本人/role照会失敗
期待：同一SQLAlchemyError伝播
旧予定：記載なし
変更：範囲承認時のみbackend/tests/unit/repositories/test_identity_repository.pyへSQLAlchemyError1本
編集先：backend/tests/unit/repositories/test_identity_repository.py
未確定：未変更契約の不足補完範囲確認

### login-ui-submit 両ログイン画面：新login応答で送信成功
予定：判断待ち
根拠：未確定
規則：Frontend §21.2：提供操作行が必要
単位：画面：未確定
差分：画面設計がないため両画面を1本にまとめる旧案の単位も確定できない。types/auth.tsがmarketer_idを必須にしているため製品の修正必要性は確認できた。
条件：旧89の両入口、marketer_idなし応答
期待：USECASE:407/452は/chatまたは/admin/usersへの遷移を定める
旧予定：#89
変更：画面行確定後frontend/features/auth/tests/authEntry.integration.test.tsxへ画面結合を計画。通信境界でMockし実画面送信と応答後の結果を確認。parser/controller単体へ置き換えない
編集先：frontend/features/auth/tests/authEntry.integration.test.tsx
未確定：SCREEN_INDEX.md:6–7の詳細欄は-、認証画面の提供操作/エラー行が存在しない

### login-ui-redirect 認証済みログイン入口：対象role=true
予定：判断待ち
根拠：未確定
規則：Frontend §21.2：提供操作行が必要
単位：画面：未確定
差分：マーケターpageは認証成功だけで遷移する旧実装。管理者pageはisAdminを参照。1画面1行単位は未定義。
条件：旧90、meの対象boolean=true
期待：USECASE:408/453の入口別遷移
旧予定：#90
変更：画面行確定後authEntry.integration.test.tsxで実Pageの通信応答と遷移を検証する計画
編集先：frontend/features/auth/tests/authEntry.integration.test.tsx
未確定：認証画面設計の行不足。API/USECASEから本数を捏造しない

### login-ui-no-role 認証済みログイン入口：対象role=false
予定：判断待ち
根拠：未確定
規則：Frontend §21.2：提供操作行が必要
単位：画面：未確定
差分：app/login/page.tsx:24–35は対象roleを見ず認証済みなら遷移する。画面テスト導出単位は未確定。
条件：旧91、meの対象boolean=false、他方ロール不問
期待：USECASE:409/454のフォーム表示
旧予定：#91
変更：画面行確定後authEntry.integration.test.tsxでフォーム保持と非遷移を検証する計画
編集先：frontend/features/auth/tests/authEntry.integration.test.tsx
未確定：認証画面設計の行不足

### login-ui-unauthenticated 未認証ログイン入口：me 401
予定：判断待ち
根拠：未確定
規則：Frontend §21.2：提供操作/エラー行が必要
単位：画面：未確定
差分：実Page両方が401を通常フォーム状態として扱う。今回変更のない動作。
条件：旧92、meがUNAUTHENTICATED
期待：フォーム表示、確認失敗案内と区別
旧予定：#92
変更：画面行確定後にauthEntry.integration.test.tsxへの対応と今回の追加範囲を判断
編集先：frontend/features/auth/tests/authEntry.integration.test.tsx
未確定：認証画面設計不足。旧予定だけを根拠に追加しない

### login-ui-credentials 両ログイン画面：role不適合の401
予定：判断待ち
根拠：未確定
規則：Frontend §21.2：エラー行が必要
単位：画面：未確定
差分：USECASE:417–420/462–465に外部仕様。controller:92–95に処理。画面エラー行と本数は未定義。
条件：旧93、login401 INVALID_CREDENTIALS
期待：入力保持、認証失敗表示、成功遷移なし
旧予定：#93
変更：画面行確定後authEntry.integration.test.tsxで実入力/通信/エラーUIを検証する計画
編集先：frontend/features/auth/tests/authEntry.integration.test.tsx
未確定：認証画面設計不足

### login-ui-me-failure ログイン入口：本人確認失敗
予定：判断待ち
根拠：未確定
規則：Frontend §21.2：エラー行が必要
単位：画面：未確定
差分：USECASE:426/471と実Pageに案内あり。ただし条件のまとめ方や画面ケース数は未定義。
条件：旧94、me500/通信失敗/timeout
期待：再読み込み案内
旧予定：#94
変更：画面エラー行確定後authEntry.integration.test.tsxへの対象を決定
編集先：frontend/features/auth/tests/authEntry.integration.test.tsx
未確定：認証画面設計不足。代表条件を独断選択しない

### login-ui-shell-admin-link 業務Shell：管理画面導線
予定：判断待ち
根拠：docs/specs/features/shell/SCREEN_DESIGN.md:23 アカウント表示条件
規則：Frontend §21.2：表示項目は提供操作行の代替にしない
単位：画面：未確定
差分：AppShell.tsx:65–69は既存isAdmin分岐。提供操作一覧と通信有無が未定義。旧true/false2条件を必須ケースとして固定しない。
条件：旧95、is_admin boolean
期待：trueのとき管理導線表示
旧予定：#95
変更：提供操作行確定後frontend/features/shell/tests/roleNavigation.integration.test.tsxの画面結合として計画
編集先：frontend/features/shell/tests/roleNavigation.integration.test.tsx
未確定：提供操作行/API有無が不足

### login-ui-shell-marketer-link 管理Shell：業務画面導線
予定：判断待ち
根拠：docs/specs/features/shell/ADMIN_SCREEN_DESIGN.md:20 業務画面への表示条件
規則：Frontend §21.2：表示項目は提供操作行の代替にしない
単位：画面：未確定
差分：LegacyAdminShell.tsx:42–44は常時表示し、新booleanを受け取るpropsもない。製品の変更必要性とテスト行不足を区別。
条件：旧96、is_marketer boolean
期待：trueのとき業務導線表示
旧予定：#96
変更：画面提供操作行確定後roleNavigation.integration.test.tsxで実管理Layout/Shellの通信と導線結果を確認する計画
編集先：frontend/features/shell/tests/roleNavigation.integration.test.tsx
未確定：提供操作行/API有無が不足

### login-ui-shell-logout-error 業務Shell：ログアウト失敗
予定：判断待ち
根拠：docs/specs/features/shell/SCREEN_DESIGN.md:34 ログアウト失敗
規則：Frontend §21.2：エラー表示1行1ケース
単位：画面：1ケース
差分：旧pending95では扱わない独立の明示エラー行。既存画面結合は未発見。今回仕様変更なし。
条件：logout API失敗
期待：共通通知へ公開エラー、本文保持
旧予定：記載なし
変更：範囲承認後roleNavigation.integration.test.tsxで実画面からlogoutを操作、通信境界で失敗応答、通知と本文保持を確認する1ケース
編集先：frontend/features/shell/tests/roleNavigation.integration.test.tsx
未確定：未変更契約の追加範囲と公開エラーの具体的Mock応答/画面条件を確認

### login-ui-admin-logout-error 管理Shell：ログアウト失敗
予定：判断待ち
根拠：docs/specs/features/shell/ADMIN_SCREEN_DESIGN.md:28 ログアウト失敗
規則：Frontend §21.2：エラー表示1行1ケース
単位：画面：1ケース
差分：旧pending96とは別の明示行。LegacyAdminShell:59–63/useLogoutController:41–42は実装済みだが画面結合未発見。未変更契約。
条件：logout API失敗
期待：共通通知で失敗/再試行案内、本文保持
旧予定：記載なし
変更：範囲承認後roleNavigation.integration.test.tsxに管理画面エラー行の1ケース。成功/失敗で別部品単体を増やさない
編集先：frontend/features/shell/tests/roleNavigation.integration.test.tsx
未確定：未変更契約の追加範囲と具体Mock応答の確定待ち

### login-ui-chat-list-error 業務Shell：会話一覧の初回/追加取得失敗
予定：範囲外
根拠：docs/specs/features/shell/SCREEN_DESIGN.md:35 会話一覧エラー
規則：Frontend §21.2：1行1ケース、業務所有者を重複計数しない
単位：画面：未確定
差分：チャットバッチ一次所有。ここでは依存として明示し、初回/追加を独断で2ケースへ分割しない。
条件：会話一覧の初回/追加取得失敗
期待：一覧内再試行、追加失敗では既存行保持
旧予定：記載なし


### login-core-csrf-existing 既存core CSRF署名helper
予定：維持
根拠：docs/specs/features/auth/API.md:41 本人束縛ダブルサブミット
規則：Backend §14.2：既存不変契約を維持、公開依存単体の代替に数えない
単位：Backend：本数未確定
差分：今回不変。deps正常/例外2本の代替にはしない。
条件：本人1/別人2、不一致/空Token
期待：本人束縛とCookie/Header一致
既存：backend/tests/unit/test_core.py:144 test_CSRFトークン_ユーザーに束縛されCookieとHeaderが一致するときだけ通る
145–150行で実署名Tokenと別人/別Token/空Tokenの判定。nonceは固定していない
旧予定：記載なし


### login-core-legacy-session 既存旧session token helper
予定：判断待ち
根拠：未確定
規則：現設計の公開JWT method定義へ独断で置換しない
単位：Backend：本数未確定
差分：JWT認証API/依存の直接単体としてカバー済みと扱うのは誤り。旧helperの利用/削除判断は今回差分から一意に導けない。
条件：旧署名sessionの期限、世代なし
期待：既存helperの読取結果
既存：backend/tests/unit/test_core.py:131 test_セッショントークン_アイドル期限は8時間で絶対期限を超えない
core.security.issue_session_token/read_session_tokenを呼び8時間/7日を確認。api.session_jwtを呼ばない
既存：backend/tests/unit/test_core.py:489 test_セッショントークン_認証世代を持たない旧形式のCookieは無効
sign_payloadで旧m形式を生成しcore.security.read_session_tokenがNoneと確認。PyJWT入口ではない
旧予定：記載なし
編集先：backend/tests/unit/test_core.py
未確定：旧helperの整理範囲確認。既存を無条件削除しない

### login-e2e-existing 既存ログイン成功E2E
予定：維持
根拠：docs/development/DOCKER.md:319-323 ログイン成功のE2E範囲
規則：画面結合は通信Mock、既存E2Eを代替計数しない
単位：Backend：本数未確定
差分：既存成功経路は維持。pending89–94のVitest画面結合やrole分岐の代替とは数えない。
条件：専用seedユーザーで実login
期待：/chatと本人メール表示、不要な会話作成なし
既存：frontend/e2e/login.spec.ts:4 メールアドレスとパスワードでログインし、チャット画面と本人の情報を表示する
18–44行フォーム操作、実login後/chat、再訪200、メール/ログアウト可視、会話作成0。E2E_LOGIN_EMAIL/PASSWORDを環境から取得
旧予定：記載なし


## チャット
root HEAD15280ddの実在テストと設計HEADeda9f0b（7951d83..eda9f0b）を比較。会話作成・一覧・履歴・実行の所有者をusers.idへ移し、認可をServiceに集約する変更と、共通HarnessのMeta・記録整合性・履歴Builder・Terminalへの伝達を同一業務バッチで評価。全行は編集前の提案。旧17メソッド36ケースは件数目標から除外する。
集計：Backend確定分63本、画面確定分9ケース。未確定：Backend=true、画面=true。
- Red編集予定：backend/tests/integration/api/sessions/test_create_session.py (既存)
- Red編集予定：backend/tests/integration/api/sessions/test_execute.py (既存)
- Red編集予定：backend/tests/integration/api/sessions/test_get_history.py (既存)
- Red編集予定：backend/tests/integration/api/sessions/test_list_sessions.py (既存)
- Red編集予定：backend/tests/integration/test_agent_record_repository.py (既存)
- Red編集予定：backend/tests/support/session_reads.py (既存)
- Red編集予定：backend/tests/support/turn_execution.py (既存)
- Red編集予定：backend/tests/unit/domain/agent/view/test_user_view_builder.py (既存)
- Red編集予定：backend/tests/unit/harness/test_agent_runner.py (既存)
- Red編集予定：backend/tests/unit/harness/test_agent_tool.py (既存)
- Red編集予定：backend/tests/unit/harness/test_agent_view_builder.py (既存)
- Red編集予定：backend/tests/unit/harness/test_confirm_preview.py (既存)
- Red編集予定：backend/tests/unit/harness/test_conversation.py (既存)
- Red編集予定：backend/tests/unit/harness/test_inmemory_agent_record_repository.py (既存)
- Red編集予定：backend/tests/unit/harness/test_task.py (既存)
- Red編集予定：backend/tests/unit/harness/test_terminal_tools.py (既存)
### chat-create-normal POST sessions：空会話の作成
予定：変更
根拠：docs/specs/features/chat/API.md:95,104 空会話の作成
規則：Backend §14.2：正常ケース行ごと1本
単位：Backend：1本
差分：本人とRole IDの区別を保存期待へ反映する必要がある
条件：有効marketer・本人認証・CSRF、Bodyなし
期待：201、user_id所有prototype、title=null、Turn/Item0
既存：backend/tests/integration/api/sessions/test_create_session.py:44 test_本人所有の空のPrototype会話を保存して返す_BodyなしでPOSTすると201で保存済みSession情報を返し本人のSessionが1件増えてTurnは0件になる
保存と返却日時、旧marketer_id所有、Turn0を検証。Item0の直接assertはない
旧予定：#35
変更：本人user_idとmarketer_idが異なる準備でDB所有者user_idと応答を照合
変更：別トランザクションでTurnとItemの両方が0であることを確認
編集先：backend/tests/integration/api/sessions/test_create_session.py


### chat-create-both POST sessions：両ロールでの作成
予定：追加
根拠：docs/specs/features/chat/API.md:96 両ロールでの作成
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：対応する両ロール作成テストは現ツリーに存在しない
条件：本人に有効adminとmarketer
期待：201、本人users.id所有
旧予定：#36
変更：既存空作成と独立して両有効Roleを準備し、本人ID所有・空Session・201を検証
編集先：backend/tests/integration/api/sessions/test_create_session.py


### chat-create-body POST sessions：Bodyを使用しない
予定：追加
根拠：docs/specs/features/chat/API.md:97,148 Bodyを使用しない
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：Body付き作成の実在テストなし
条件：Bodyが送られる
期待：Bodyを入力・所有者に採用せず本人の空Session
旧予定：#37
変更：Bodyに文章と他人IDを与え、本人users.id所有とTurn/Item0を保存結果から確認。具体値は承認時に確定
編集先：backend/tests/integration/api/sessions/test_create_session.py


### chat-create-401 POST sessions：UNAUTHENTICATED
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:184 本人認証失敗
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：仕様維持、F-createの準備と所有者照会のみ編集予定
条件：本人認証失敗
期待：401共通JSON、Session追加0
既存：backend/tests/integration/api/sessions/test_create_session.py:70 test_未認証の会話作成を拒否する_認証Cookieなしなら401_UNAUTHENTICATEDでSessionは増えない
Cookie削除、401/code、旧所有者のSession数不変
旧予定：記載なし
変更：session_owner/_session_idsのuser_id準備を利用。認証単体はlogin依存
編集先：backend/tests/integration/api/sessions/test_create_session.py


### chat-create-csrf POST sessions：CSRF_VALIDATION_FAILED
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:185 CSRF失敗
規則：Backend §14.2：同じAPIエラー行は1本
単位：Backend：1本
差分：1エラー行に2メソッド。仕様/ケース維持、今回統合しない
条件：Origin/Token不正
期待：403共通JSON
既存：backend/tests/integration/api/sessions/test_create_session.py:81 test_許可外Originからの会話作成を拒否する_Originがother_exampleなら403_CSRF_VALIDATION_FAILEDでSessionは増えない
許可外Originの403とSession不変
既存：backend/tests/integration/api/sessions/test_create_session.py:91 test_CSRF検証に失敗した会話作成を拒否する_CSRFヘッダーなしなら403_CSRF_VALIDATION_FAILEDでSessionは増えない
Header欠落の同じ403とSession不変
旧予定：記載なし
変更：両既存テストのsession_owner/_session_ids準備だけ追随。将来の統合は今回編集範囲から除外
編集先：backend/tests/integration/api/sessions/test_create_session.py


### chat-create-forbidden POST sessions：MARKETER_FORBIDDEN
予定：追加
根拠：docs/specs/features/chat/API.md:17-19,135-137,186 ロール拒否はSession作成前
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：API135-137/186から作成抑止を導出。旧38のruntime作成0は別の追加期待であり、Task/Runner/モデル各構築0へ分解する根拠にはならない
条件：本人認証/CSRF成功、marketerなし/無効
期待：403共通JSON、Session追加0、会話作成処理なし
旧予定：#38
変更：既存session_owner/_session_idsを利用し本人を保持したRole変更で403と保存不変を確認
変更：API135-137の会話作成公開境界の非呼出しを観測。Task/Runner/モデルのコンストラクタcount0は必須assertに含めない
編集先：backend/tests/integration/api/sessions/test_create_session.py


### chat-create-save POST sessions：保存失敗と空Session保存の原子性
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:118-124,187 Session保存失敗
規則：Backend §14.2：エラーと原子性を兼用
単位：Backend：1本
差分：保証維持、新設不要。所有者読取だけ追随
条件：flush後commit前失敗
期待：500、rollback、偽成功なし
既存：backend/tests/integration/api/sessions/test_create_session.py:102 test_会話保存失敗を内部情報なしの公開エラーへ変換する_DB例外なら500_AGENT_SESSION_SAVE_FAILEDでSessionは増えず例外詳細を返さない
original_flush後失敗、注入確認、別SessionLocalで不変確認
旧予定：記載なし
変更：_session_idsをuser_idへ。既存の注入/応答/rollback期待を維持
編集先：backend/tests/integration/api/sessions/test_create_session.py


### chat-create-internal POST sessions：INTERNAL_ERROR
予定：判断待ち
根拠：docs/specs/features/chat/API.md:188 本人/ロール取得障害
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：createの保存失敗テストは認証DB障害を検証しない。従来要件であり今回無条件に全新規追加しない
条件：本人認証・Role取得DB障害
期待：500共通JSON、Session0
旧予定：記載なし
変更：login共通障害テストとの結合保証範囲を確認し、chat入口の既存不足を今回補うか承認を得る
編集先：backend/tests/integration/api/sessions/test_create_session.py
未確定：既存不足の今回補完範囲の承認待ち

### chat-list-first GET sessions：先頭取得
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:203,256,276 先頭取得
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：初回正常1行に取得規則9本とCSRF不要の既存1本が対応。仕様維持、今回統合しない
条件：cursorなし、limit省略/指定
期待：既定20、上限50、0件空、updated_at/ID降順
既存：backend/tests/integration/api/sessions/test_list_sessions.py:64 test_本人の会話がない場合は空一覧を返す_0件なら200でsessionsが空配列とnext_cursorがnull
空一覧
既存：backend/tests/integration/api/sessions/test_list_sessions.py:68 test_保存済みのSession情報を返す_1件なら200でsession_idとtitleとcreated_atとupdated_atが保存値に一致
保存値
既存：backend/tests/integration/api/sessions/test_list_sessions.py:77 test_対話前の会話も一覧に含める_Turnが0件でtitleがnullならnullのまま返す
null/Turn0
既存：backend/tests/integration/api/sessions/test_list_sessions.py:114 test_最終更新日時の新しい順に返す_ID順とupdated_at順が異なる3件をupdated_at降順で返す
日時降順
既存：backend/tests/integration/api/sessions/test_list_sessions.py:121 test_最終更新日時が同じ場合はIDの大きい順に返す_updated_atが同じ3件をID降順で返す
同値ID降順
既存：backend/tests/integration/api/sessions/test_list_sessions.py:127 test_件数省略時は20件を返す_対象が21件なら20件と空でないnext_cursorを返す
既定20
既存：backend/tests/integration/api/sessions/test_list_sessions.py:135 test_指定件数の下限を受け付ける_limitが1で対象が2件なら1件と空でないnext_cursorを返す
limit1
既存：backend/tests/integration/api/sessions/test_list_sessions.py:143 test_指定件数の上限を受け付ける_limitが50で対象が51件なら50件と空でないnext_cursorを返す
limit50
既存：backend/tests/integration/api/sessions/test_list_sessions.py:158 test_続きがない場合はCursorを返さない_limitが20で対象が19件または20件ならnext_cursorがnull
末尾null、2param
既存：backend/tests/integration/api/sessions/test_list_sessions.py:244 test_CSRFトークンなしで一覧取得できる_有効な認証Cookieだけなら200
GETのCSRF不要を確認。初回取得の共通認証期待であり独立追加本数なし
旧予定：記載なし
変更：列挙10本のsession_list/insert_session/insert_sessions準備のみ追随。期待/ケース追加なし
編集先：backend/tests/support/session_reads.py


### chat-list-next GET sessions：続き取得
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:204,277 続き取得
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：正常1行に2本。今回の統合予定から除外
条件：返却cursorで続き
期待：最終null、重複欠落なし
既存：backend/tests/integration/api/sessions/test_list_sessions.py:166 test_返却されたCursorで続きを取得できる_5件をlimit2で巡回すると全件を重複と欠落なく取得し最終Cursorがnull
_pagesで全ページ
既存：backend/tests/integration/api/sessions/test_list_sessions.py:172 test_同一更新日時の途中から続きを取得できる_updated_atが同じ5件をlimit2で巡回するとID降順を維持し重複と欠落がない
同値境界の全ページ
旧予定：記載なし
変更：session_list/insert_sessions経由の所有者準備を追随、2本の期待維持
編集先：backend/tests/support/session_reads.py


### chat-list-scope GET sessions：表示対象の分離
予定：統合
根拠：docs/specs/features/chat/API.md:205,213 本人と定義による分離
規則：Backend §14.2：1正常行1本
単位：Backend：1本
差分：旧案39を単純追加するより既存178を中心に86/93/100を同じ正常行へ統合できる。40はchangesで39へ統合済み
条件：同社/他社の別人と本人research混在
期待：本人users.idのprototypeだけでページング
既存：backend/tests/integration/api/sessions/test_list_sessions.py:86 test_本人の会話だけを返す_同じ会社の別マーケターのSessionを含めない
旧owner11/12の分離
既存：backend/tests/integration/api/sessions/test_list_sessions.py:93 test_会社をまたいで会話を公開しない_別会社のSessionを含めない
旧owner11/13の分離
既存：backend/tests/integration/api/sessions/test_list_sessions.py:100 test_Prototypeの会話だけを返す_本人所有でもagentがresearchのSessionを含めない
本人research除外
既存：backend/tests/integration/api/sessions/test_list_sessions.py:178 test_表示対象だけでページングする_別所有者と別会社と別Agent定義が混在しても本人のPrototype会話だけでページを満たし続きの有無を返す
実DB混在をlimit2で101,102/103へページング
旧予定：#39 / #40
変更：混在Sessionのownerをusers.idへ移行
変更：同じ正常行の分離とページ充足を1メソッドへ集約。SQL抽出・順序は実DB/APIで確認しFake単体で代用しない
変更：同社/他社2paramを固定目標とせず、混在1準備かparamかを承認時に確定
編集先：backend/tests/integration/api/sessions/test_list_sessions.py
編集先：backend/tests/support/session_reads.py


### chat-list-running GET sessions：実行中会話の一覧
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:206 実行中会話
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：正常1行に2本、期待維持
条件：runningあり
期待：返却、復旧・生成・業務なし
既存：backend/tests/integration/api/sessions/test_list_sessions.py:107 test_実行中の会話も一覧に含める_runningのTurnを持つSessionも返す
返却ID
既存：backend/tests/integration/api/sessions/test_list_sessions.py:251 test_一覧取得で中断復旧や会話更新を行わない_開始から331秒のrunningと保存済み履歴があっても取得前後のDB内容が一致
snapshot不変とfixture生成guard。復旧関数のcount0を直接観測しない
旧予定：記載なし
変更：session_list/insert_sessionのowner準備のみ追随。追加/統合なし
編集先：backend/tests/support/session_reads.py


### chat-list-invalid GET sessions：INVALID_ARGUMENT
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:292 limit/cursor不正
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：1エラー行に4本、既存仕様維持
条件：limit/cursor不正
期待：400、成功補完なし
既存：backend/tests/integration/api/sessions/test_list_sessions.py:198 test_不正な取得件数を拒否する_limitが0と負数と51と小数と非数値と空文字なら400でINVALID_ARGUMENT
6param
既存：backend/tests/integration/api/sessions/test_list_sessions.py:210 test_不正なCursorを拒否する_空文字と不正エンコードと壊れたJSONなら400でINVALID_ARGUMENT
3param
既存：backend/tests/integration/api/sessions/test_list_sessions.py:214 test_別用途のCursorを拒否する_sessions以外の種別なら400でINVALID_ARGUMENT
種別
既存：backend/tests/integration/api/sessions/test_list_sessions.py:234 test_Cursorの必須値と型を検証する_updated_atとidの欠落または不正な型と日時なら400でINVALID_ARGUMENT
9param、_error37で応答/DB不変
旧予定：記載なし
変更：session_list準備のみ追随、値/型違いの追加や今回統合なし
編集先：backend/tests/support/session_reads.py


### chat-list-401 GET sessions：UNAUTHENTICATED
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:293 本人認証失敗
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：仕様維持、共有認証単体はlogin
条件：Cookieなし
期待：401 JSON
既存：backend/tests/integration/api/sessions/test_list_sessions.py:238 test_未認証の一覧取得を拒否する_認証Cookieなしなら401でUNAUTHENTICATED
Cookie削除と_error
旧予定：記載なし
変更：利用するsession_list/_open_session_readの準備変更を明示。401期待は維持
編集先：backend/tests/support/session_reads.py


### chat-list-forbidden GET sessions：MARKETER_FORBIDDEN
予定：追加
根拠：docs/specs/features/chat/API.md:240,294 一覧取得なしの権限拒否
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：一覧取得なしはAPI240に明示。前回レビューだけを根拠にしない
条件：本人認証済みmarketerなし/無効
期待：403、一覧取得0、空一覧成功に置換しない
旧予定：#41
変更：一覧取得の適切な公開境界の非呼出しを直接観測する。全層を個別固定せず、API240の保証に必要な境界に限定
変更：本人認証は実経路で成立させRoleだけ変更。共通JSON全属性/保存不変を確認
編集先：backend/tests/integration/api/sessions/test_list_sessions.py
編集先：backend/tests/support/session_reads.py


### chat-list-internal GET sessions：INTERNAL_ERROR
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:295 取得障害
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：一覧障害保証維持、認証DB共有単体はlogin依存
条件：本人/Role/一覧取得DB障害
期待：500、成功data/内部詳細なし
既存：backend/tests/integration/api/sessions/test_list_sessions.py:260 test_一覧取得失敗を空一覧で補完しない_DB取得時に例外が発生したら500でINTERNAL_ERRORを返し成功dataと内部例外詳細を返さない
list依存OperationalError、試行とDB不変
旧予定：記載なし
変更：session_list/insert_session準備のみ移行
編集先：backend/tests/support/session_reads.py


### chat-history-empty GET history：空会話の復元
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:308 空会話
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：期待維持、同期項目による独立追加なし
条件：Turnなし
期待：空turns/idle
既存：backend/tests/integration/api/sessions/test_get_history.py:72 test_対話前の会話を空履歴として復元する_Turnが0件なら200で保存済みSession情報と空のturnsとhas_moreがFalseとexecutionがidleを返す
data完全一致
既存：backend/tests/integration/api/sessions/test_get_history.py:209 test_空Sessionは最新TurnIDがNoneでcurrentを返す
同期結果
旧予定：記載なし
変更：history/insert_sessionのowner準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-history-saved GET history：保存済み結果の復元
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:309,64-68 保存値の復元
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：正常1行の6分割、今回不変
条件：completed/failed/cancelled
期待：保存結果/公開エラー保持
既存：backend/tests/integration/api/sessions/test_get_history.py:78 test_保存済みの会話履歴を再生成せず復元する_completedのTurnが1件なら200で保存済みSessionとTurnとItemのIDと本文とUTC日時を返す
完全一致/guard
既存：backend/tests/integration/api/sessions/test_get_history.py:114 test_利用者向けItemだけを履歴へ公開する_入力と回答処理結果と確定提示と内部記録があれば入力と回答処理結果と確定提示だけを返す
内部除外
既存：backend/tests/integration/api/sessions/test_get_history.py:132 test_保存済み番号で履歴を並べ欠番を維持する_Turn番号が1と3でItem番号が2と5なら各番号の昇順で返し再採番しない
番号と順序
既存：backend/tests/integration/api/sessions/test_get_history.py:145 test_失敗したTurnの入力と成功済み業務結果を保持する_EXECUTION_FAILEDなら200で保存済み入力と業務成功結果とAGENT_EXECUTION_FAILEDを返し内部エラー詳細を公開しない
失敗と成功結果
既存：backend/tests/integration/api/sessions/test_get_history.py:158 test_中止したTurnを失敗と区別して復元する_EXECUTION_CANCELLEDなら200で保存済み入力と処理結果とTURN_CANCELLEDを返しTurnのstatusはcancelledになる
cancelled/成功保持
既存：backend/tests/integration/api/sessions/test_get_history.py:420 test_履歴確認だけで生成や業務処理を実行しない_復旧不要の会話をGETするとモデルとRunnerとToolと業務の実行は0回で保存状態は変わらない
snapshot/guard
旧予定：記載なし
変更：history/insert_session準備のみ追随。上記6本の保存/公開/非実行期待を維持
編集先：backend/tests/support/session_reads.py


### chat-history-past GET history：過去ページ取得
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:310,398-403,419-421 過去ページ
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：1正常行の複数分割、今回統合なし
条件：before境界
期待：昇順/続き/同期位置
既存：backend/tests/integration/api/sessions/test_get_history.py:171 test_履歴の既定件数で最新ページを返す_Turnが21件でlimitを省略するとTurn番号2から21を昇順で返しhas_moreはTrueになる
既定20
既存：backend/tests/integration/api/sessions/test_get_history.py:226 test_指定件数と過去位置で履歴を重複なく取得する_Turn番号が1から5でlimitが2なら4と5を返しbefore_turn_numberが4なら2と3を返す
2ページdisjoint
既存：backend/tests/integration/api/sessions/test_get_history.py:238 test_最古の履歴まで取得したら続きなしを返す_Turn番号が1から3でbefore_turn_numberが2なら1だけを返しhas_moreはFalseになる
末尾False
既存：backend/tests/integration/api/sessions/test_get_history.py:248 test_履歴取得件数の上限を受け付ける_Turnが51件でlimitが50ならTurn番号2から51を返しhas_moreはTrueになる
上限50
既存：backend/tests/integration/api/sessions/test_get_history.py:202 test_過去ページ取得でも会話全体の最新TurnIDで更新を判定する
ページ外最新205
旧予定：記載なし
変更：history/insert_sessionの準備のみ追随、上記5本の期待維持
編集先：backend/tests/support/session_reads.py


### chat-history-execution GET history：実行状態確認
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:311 実行状態
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：正常1行に4本、今回期待維持
条件：running/回答待ち
期待：running/idleの区別
既存：backend/tests/integration/api/sessions/test_get_history.py:270 test_処理中でも完了を待たず保存済み履歴を取得できる_開始から30秒のTurn203がrunningなら200で保存済み入力とexecutionがrunningと203と開始日時を返す
wait_for/未確定提示除外/DB不変
既存：backend/tests/integration/api/sessions/test_get_history.py:300 test_質問への回答待ちを実行中と混同しない_最新TurnがcompletedのAskUser提示でrunningがなければexecutionはidleで保存済み質問を返す
AskUser待ちidle
既存：backend/tests/integration/api/sessions/test_get_history.py:310 test_承認への回答待ちを実行中と混同しない_最新TurnがcompletedのConfirm提示でrunningがなければexecutionはidleで保存済み確認内容を返す
Confirm待ちidle
既存：backend/tests/integration/api/sessions/test_get_history.py:320 test_処理中から終了への変化を履歴GETで確認できる_初回GETでTurn203がrunningならrunningを返しDBでcompletedと提示を確定後の再GETではidleと保存済み提示を返す
DB完了後再GET
旧予定：記載なし
変更：historyのowner準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-history-outside GET history：ページ外の実行状態
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:312 ページ外running
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：仕様/期待維持
条件：古いページ、ページ外running
期待：executionは会話全体
既存：backend/tests/integration/api/sessions/test_get_history.py:289 test_履歴ページ外の実行も会話全体の状態へ反映する_返却ページがTurn201だけでTurn203がrunningならexecutionはrunningと203を返す
返却201/execution203
旧予定：記載なし
変更：historyのowner準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-history-boundary GET history：中断境界
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:313 330秒
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：仕様/期待維持
条件：330秒
期待：running維持
既存：backend/tests/integration/api/sessions/test_get_history.py:340 test_復旧判定時間内の実行を中断扱いしない_running開始から330秒ちょうどならexecutionはrunningでTurnとToolとLLM記録を変更しない
snapshot一致/実行guard
旧予定：記載なし
変更：historyのowner準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-history-recovery GET history：中断復旧
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:314,339-345 331秒
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：正常期待維持、原子性不足は別行
条件：331秒running
期待：関連終了、成功結果保持、idle
既存：backend/tests/integration/api/sessions/test_get_history.py:353 test_中断した実行を復旧して結果確認を終えられる_running開始から331秒ならTurnと未終了Toolと未確定LLMを終了させTURN_INTERRUPTEDとexecutionがidleを返す
別DBセッションでTurn/Tool/LLM/成功結果
旧予定：記載なし
変更：historyのowner準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-history-again GET history：復旧済みの再取得
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:315 復旧済み
規則：Backend §14.2：正常行1本
単位：Backend：1本
差分：仕様/期待維持
条件：復旧後再GET
期待：結果不変、再実行0
既存：backend/tests/integration/api/sessions/test_get_history.py:376 test_復旧済みの会話を再取得しても結果を変更しない_中断復旧後に同じ履歴GETを再実行すると終了日時と保存済み結果は同一で業務実行は0回になる
全data/snapshot/guard
旧予定：記載なし
変更：historyのowner準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-history-invalid GET history：INVALID_ARGUMENT
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:427,375-378 Path/query不正
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：1エラー行に5本。expected引数は型制約に根拠、エラー表への条件補作なし
条件：Path/query不正
期待：400 JSON
既存：backend/tests/integration/api/sessions/test_get_history.py:215 test_不正な期待位置は400でINVALID_ARGUMENTを返す
5param、IDなし
既存：backend/tests/integration/api/sessions/test_get_history.py:258 test_履歴取得件数の下限違反を拒否する_limitが0なら400_INVALID_ARGUMENTを返す
limit0
既存：backend/tests/integration/api/sessions/test_get_history.py:262 test_履歴取得件数の上限超過を拒否する_limitが51なら400_INVALID_ARGUMENTを返す
limit51
既存：backend/tests/integration/api/sessions/test_get_history.py:266 test_不正な過去位置で履歴を取得させない_before_turn_numberが0なら400_INVALID_ARGUMENTを返す
before0
既存：backend/tests/integration/api/sessions/test_get_history.py:416 test_不正な会話IDで履歴を取得させない_session_idが0なら400_INVALID_ARGUMENTを返す
Path0
旧予定：記載なし
変更：history準備のみ追随。命名/param整理は今回編集対象から除外
編集先：backend/tests/support/session_reads.py


### chat-history-401 GET history：UNAUTHENTICATED
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:428 本人認証失敗
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：期待維持、共通認証単体はlogin
条件：Cookieなし
期待：401
既存：backend/tests/integration/api/sessions/test_get_history.py:390 test_未認証で会話履歴を公開しない_認証Cookieなしなら401_UNAUTHENTICATEDを返す
snapshot/生成guard
旧予定：記載なし
変更：historyのowner準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-history-forbidden GET history：MARKETER_FORBIDDEN
予定：追加
根拠：docs/specs/features/chat/API.md:355,429 履歴/復旧なし
規則：エラー行1本
単位：Backend：1本
差分：API355/429の履歴/復旧抑止を検証。Task生成なしの明示契約はService既存テストの直接監視とAPI既存実行抑止に対応する
条件：本人Session/331秒runningを保持、Roleなし/無効
期待：403/履歴0/復旧0/running維持
旧予定：#43
変更：Roleだけ変更し共通403と全記録不変を確認
変更：適切な履歴取得/復旧境界の非呼出しを直接観測
変更：APIの既存生成/業務実行抑止を維持。Task factory/Runner/モデルの新規構築数assertをAPIへ追加しない。Task生成0の直接監視はService既存226/242/342の維持へ対応
編集先：backend/tests/integration/api/sessions/test_get_history.py
編集先：backend/tests/support/session_reads.py


### chat-history-notfound GET history：AGENT_SESSION_NOT_FOUND
予定：統合
根拠：docs/specs/features/chat/API.md:24,322,358-364,430 認可後だけ履歴/復旧へ
規則：エラー行1本
単位：Backend：1本
差分：3本を同一404へ統合。履歴/復旧抑止とTask生成なしの確認先を区別する
条件：同社/他社別人、不存在、本人research
期待：同じ404、履歴/復旧0、記録不変
既存：backend/tests/integration/api/sessions/test_get_history.py:396 test_不存在の会話履歴を取得させない_session_idが不存在なら404_AGENT_SESSION_NOT_FOUNDを返す
999不存在
既存：backend/tests/integration/api/sessions/test_get_history.py:400 test_管理ユーザーでも他人の会話履歴を取得させない_同じ会社の別ユーザー所有Sessionなら404_AGENT_SESSION_NOT_FOUNDを返す
別owner/331秒running/不変/既存実行guard
既存：backend/tests/integration/api/sessions/test_get_history.py:409 test_対象外のエージェント定義の履歴を公開しない_本人所有でもagentがresearchなら404_AGENT_SESSION_NOT_FOUNDを返す
research
旧予定：#42
変更：user_id所有へ移行し既存404条件を統合。他社条件の対応と具体paramは承認時に確定
変更：331秒runningを準備し、実Serviceが履歴/復旧より先に拒否することを呼出し監視とDB不変で確認
変更：Task生成0の直接監視はService既存226/242/342の維持へ対応。APIでは既存実行抑止を維持し、Task factory/Runner/モデルの新規構築数assertを追加しない
編集先：backend/tests/integration/api/sessions/test_get_history.py
編集先：backend/tests/support/session_reads.py


### chat-history-internal GET history：INTERNAL_ERROR
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:431 履歴/復旧DB障害
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：既存期待維持、原子性の拡張は別行の判断待ち
条件：DB障害
期待：500、空履歴/idle補完なし
既存：backend/tests/integration/api/sessions/test_get_history.py:431 test_履歴取得失敗を空履歴やidleで補完しない_履歴取得時にDB例外が発生すると500_INTERNAL_ERRORを返し成功dataと内部例外詳細を返さない
取得OperationalError。復旧中途失敗の証拠とは異なる
旧予定：記載なし
変更：historyの準備のみ追随
編集先：backend/tests/support/session_reads.py


### chat-extra-history-sync 履歴同期の既存API契約
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:401-421 history_sync
規則：項目差だけで独立追加なし
単位：独立追加の導出なし
差分：独立正常行を増やす根拠なし、既存期待維持
条件：期待位置/番号とID
期待：同期結果と最新位置
既存：backend/tests/integration/api/sessions/test_get_history.py:181 test_期待位置を省略すると200でcurrentと最新TurnIDを返す
最新203
既存：backend/tests/integration/api/sessions/test_get_history.py:188 test_期待位置が最新TurnIDと一致すると200でcurrentを返す
期待203
既存：backend/tests/integration/api/sessions/test_get_history.py:194 test_期待位置より会話が進むと200でrefresh_requiredを返す
期待221/最新245
既存：backend/tests/integration/api/sessions/test_get_history.py:219 test_最新TurnはIDの大小ではなく保存されたTurn番号で判定する
番号順でID201最新
旧予定：記載なし
変更：history準備のみ追随、4本の期待維持
編集先：backend/tests/support/session_reads.py


### chat-execute-initial POST turns：初回入力
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:446 初回入力
規則：正常行1本
単位：Backend：1本
差分：応答/保存期待維持
条件：空Session
期待：200 SSE、入力/Turn/提示保存
既存：backend/tests/integration/api/sessions/test_execute.py:77 test_初回入力から保存済み提示までをSSEで返す_空Sessionへ開始を送ると200で開始と提示と完了を配信しTurnはcompletedになる
イベント列/保存ID・本文/完了
旧予定：記載なし
変更：executionのuser_id準備へ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-chat POST turns：Chat回答
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:447 Chat回答
規則：正常行1本
単位：Backend：1本
差分：1正常行に2本、今回統合なし
条件：最新未回答Chat
期待：正規化/結果/次提示保存
既存：backend/tests/integration/api/sessions/test_execute.py:92 test_Chatへの回答から次の提示を生成する_reply_to_item_idが401でcontentが追加なら回答と次の提示を保存してcompletedで終了する
SSE/保存本文
既存：backend/tests/integration/api/sessions/test_execute.py:105 test_Chat回答の前後空白を除去して保存する_contentが前後空白と内部改行を含むなら内部改行を保持した本文を保存する
空白/改行
旧予定：記載なし
変更：executionのowner準備追随、既存2本の期待維持
編集先：backend/tests/support/turn_execution.py


### chat-execute-ask POST turns：AskUser回答
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:448 質問回答
規則：正常行1本
単位：Backend：1本
差分：期待維持
条件：全answers
期待：保存質問/label対応
既存：backend/tests/integration/api/sessions/test_execute.py:127 test_AskUserの回答を保存済み質問へ対応付ける_reply_to_item_idが401でchoiceがrecommendedなら保存済み選択肢Aを処理結果へ保存してcompletedで終了する
question/answer A保存
旧予定：記載なし
変更：executionのowner準備追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-approve POST turns：Confirm承認
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:449 承認
規則：正常行1本
単位：Backend：1本
差分：API期待維持、Task33の検証補強とは別
条件：approved=true
期待：業務1回/成功保存後生成
既存：backend/tests/integration/api/sessions/test_execute.py:179 test_Confirmの承認で登録された業務だけを実行する_reply_to_item_idが401でapprovedがTrueならデモ業務を1回実行し成功結果を保存してcompletedで終了する
calls1/成功JSON。生成入力本文の直接照合はTask168
旧予定：記載なし
変更：executionのowner準備追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-reject POST turns：非承認
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:450 非承認
規則：正常行1本
単位：Backend：1本
差分：期待維持
条件：approved=false/reason
期待：業務0/意思保持/生成
既存：backend/tests/integration/api/sessions/test_execute.py:190 test_Confirmの非承認では業務を実行しない_approvedがFalseでreasonが修正なら業務実行0回で非承認結果を保存してcompletedで終了する
calls0/非承認結果
旧予定：記載なし
変更：executionのowner準備追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-business-failure POST turns：明確な業務失敗
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:451 業務失敗後生成
規則：正常行1本
単位：Backend：1本
差分：期待維持
条件：BusinessFailure
期待：failed結果保存/生成継続
既存：backend/tests/integration/api/sessions/test_execute.py:384 test_明確な業務失敗後も生成を継続する_承認業務がDEMO_ACTION_FAILEDなら失敗結果を保存し次の提示成功時はcompletedの終了イベントを返す
保存/生成入力failed一致、業務1/完了
旧予定：記載なし
変更：executionのowner準備追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-generation-failure POST turns：受付後生成失敗
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:452 受付後失敗
規則：正常行1本
単位：Backend：1本
差分：1行に初回/回答の2分割、今回統合なし
条件：受付後LLM失敗
期待：200 failed/受付・成功保持
既存：backend/tests/integration/api/sessions/test_execute.py:370 test_生成失敗を受付前JSONエラーへ戻さない_受付後にLLMがRuntimeErrorならHTTP200のままfailedの終了イベントを返しTurnのEXECUTION_FAILEDを保存する
初回の受付後失敗
既存：backend/tests/integration/api/sessions/test_execute.py:398 test_業務成功後の生成失敗でも成功結果を保持する_デモ業務成功後にLLMがRuntimeErrorなら業務実行1回で成功結果と回答済み状態を残してfailedで終了する
成功結果/受付保持
旧予定：記載なし
変更：execution準備追随。Task正常の補強をAPI本体変更と混同しない
編集先：backend/tests/support/turn_execution.py


### chat-execute-finish-failure POST turns：終了保存失敗
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:453 保存不能
規則：正常行1本
単位：Backend：1本
差分：既存期待維持、原子性拡張はchat-atomic-completeで保留
条件：complete/finish不能
期待：偽終了なし
既存：backend/tests/integration/api/sessions/test_execute.py:414 test_終了状態を保存できないとき完了を偽装しない_Turn終了のDB保存が失敗すると未保存のexecution_finishedを配信しない
入口OSError/両試行/running。Tx中途失敗とは別
旧予定：記載なし
変更：execution準備のみ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-accept POST turns：Accept許可
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:454,547-552 SSE許可
規則：正常行1本
単位：Backend：1本
差分：1行3本、今回統合なし
条件：SSE許可
期待：200 SSE
既存：backend/tests/integration/api/sessions/test_execute.py:201 test_Accept省略時もSSEで実行する_Acceptヘッダーなしなら200でtext_event_streamを返す
Header省略
既存：backend/tests/integration/api/sessions/test_execute.py:210 test_ワイルドカードによるSSE許可を受け付ける_Acceptが全メディア許可なら200でSSEを返す
*/*
既存：backend/tests/integration/api/sessions/test_execute.py:216 test_JSONの優先度が高くてもSSEを許可していれば実行する_Acceptがapplication_jsonとtext_event_streamのq値0点9なら200でSSEを返す
q.9
旧予定：記載なし
変更：execution準備のみ追随、3期待維持
編集先：backend/tests/support/turn_execution.py


### chat-execute-email POST turns：メール質問
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:455 メールlabel
規則：正常行1本
単位：Backend：1本
差分：期待維持
条件：異なるメールlabel
期待：保存/回答/生成入力保持
既存：backend/tests/integration/api/sessions/test_execute.py:137 test_メールアドレスの選択肢を保持して回答を受け付ける_aliceとbobのメールを提示して推奨案へ回答すると200で元の選択肢とaliceの回答結果を保存する
2POST/保存/生成入力alice
旧予定：記載なし
変更：execution準備のみ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-invalid POST turns：INVALID_ARGUMENT
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:626 不正入力
規則：エラー行1本
単位：Backend：1本
差分：1エラー行7本、今回入力期待維持
条件：Path/JSON/排他/型/文字数/質問照合/提示種別
期待：400/field_errors/受付なし
既存：backend/tests/integration/api/sessions/test_execute.py:117 test_Chat回答の文字数上限超過を拒否する_contentが4001文字なら400_INVALID_ARGUMENTでTurnと回答記録を増やさない
reply.content TOO_LONG
既存：backend/tests/integration/api/sessions/test_execute.py:169 test_保存済み質問と回答の件数不一致を拒否する_質問が2問で回答が1件なら400_INVALID_ARGUMENTでTurnと回答記録を増やさない
2問/1回答
既存：backend/tests/integration/api/sessions/test_execute.py:256 test_初回入力と回答形式の混在を拒否する_messageとreply_to_item_id401を同時指定すると400_INVALID_ARGUMENTをJSONで返す
排他違反
既存：backend/tests/integration/api/sessions/test_execute.py:260 test_空白だけの初回入力を拒否する_messageが空白と改行だけなら400_INVALID_ARGUMENTでmessageのREQUIREDを返す
REQUIRED
既存：backend/tests/integration/api/sessions/test_execute.py:265 test_初回入力の文字数上限超過を拒否する_messageが4001文字なら400_INVALID_ARGUMENTでmessageのTOO_LONGを返す
TOO_LONG
既存：backend/tests/integration/api/sessions/test_execute.py:281 test_提示以外のItemへの回答を拒否する_reply_to_item_idがuser_messageの401なら400_INVALID_ARGUMENTをJSONで返す
Item種別
既存：backend/tests/integration/api/sessions/test_execute.py:288 test_提示の回答型に合わない入力を拒否する_Confirmへのapprovedが文字列trueなら400_INVALID_ARGUMENTをJSONで返す
厳密bool
旧予定：記載なし
変更：executionの準備のみ追随。_assert_rejectedの応答/件数/LLM/業務0を保持。今回統合/条件追加なし
編集先：backend/tests/support/turn_execution.py


### chat-execute-401 POST turns：UNAUTHENTICATED
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:627 本人認証失敗
規則：エラー行1本
単位：Backend：1本
差分：期待維持、共有単体login依存
条件：Cookieなし
期待：401 JSON
既存：backend/tests/integration/api/sessions/test_execute.py:230 test_未認証の実行要求を拒否する_認証Cookieなしなら401_UNAUTHENTICATEDをJSONで返す
件数/モデル0
旧予定：記載なし
変更：execution準備のみ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-csrf POST turns：CSRF_VALIDATION_FAILED
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:628 CSRF失敗
規則：エラー行1本
単位：Backend：1本
差分：1エラー行2本、期待維持
条件：Origin/Token不正
期待：403 JSON
既存：backend/tests/integration/api/sessions/test_execute.py:236 test_許可外Originからの実行要求を拒否する_Originがother_exampleなら403_CSRF_VALIDATION_FAILEDをJSONで返す
Origin
既存：backend/tests/integration/api/sessions/test_execute.py:240 test_CSRF不正の実行要求を拒否する_CSRFヘッダーなしなら403_CSRF_VALIDATION_FAILEDをJSONで返す
Header
旧予定：記載なし
変更：execution準備のみ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-forbidden POST turns：MARKETER_FORBIDDEN
予定：追加
根拠：docs/specs/features/chat/API.md:17-19,477-483,507-519,629 ロール拒否は受付/実行前
規則：エラー行1本
単位：Backend：1本
差分：APIは認可前の受付/実行抑止。旧45のTask生成0は構築抑止の追加期待であり設計から一意に導けたとは断定しない
条件：本人/CSRF成功、Roleなし/無効
期待：403共通JSON、Turn/回答受付・復旧・SSE開始なし
旧予定：#45
変更：本人/Session/正規CSRFを維持しRoleだけ変更
変更：認可前のTask.run/resumeとrecover_staleの非呼出し、DB全記録不変、共通JSON/非SSEを確認
変更：Task factory/Runner/モデルの構築count0を今回の必須assertに含めない。旧期待の採否はexpectationReviewの保留へ分離
編集先：backend/tests/integration/api/sessions/test_execute.py
編集先：backend/tests/support/turn_execution.py


### chat-execute-notfound POST turns：AGENT_SESSION_NOT_FOUND
予定：統合
根拠：docs/specs/features/chat/API.md:24,462,478-483,512-519,630 認可拒否は復旧/実行前
規則：エラー行1本
単位：Backend：1本
差分：2本を統合。runtime呼出し抑止とTaskオブジェクト構築抑止は別
条件：別owner/不存在/本人research、初回/回答
期待：同じ404/受付・復旧・SSEなし
既存：backend/tests/integration/api/sessions/test_execute.py:246 test_不存在Sessionへの実行を拒否する_session_idが不存在なら404_AGENT_SESSION_NOT_FOUNDをJSONで返す
不存在初回
既存：backend/tests/integration/api/sessions/test_execute.py:250 test_他人のSessionへの実行で情報を公開しない_session_idが同じ会社の別ユーザー所有なら404_AGENT_SESSION_NOT_FOUNDをJSONで返す
別owner初回/保存・モデル・業務不変
旧予定：#44
変更：user_id/実Serviceで同じ404を検証、具体ケース組合せは承認時に明示
変更：別Txで全記録不変、run/resume/recoverの非呼出し、JSON/非SSEを確認
変更：Task/Runner/モデル構築0の新規assertは追加しない。旧44のTask0の意味は確認事項へ分離
編集先：backend/tests/integration/api/sessions/test_execute.py
編集先：backend/tests/support/turn_execution.py


### chat-execute-presentation POST turns：AGENT_PRESENTATION_NOT_FOUND
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:631 提示参照不可
規則：エラー行1本
単位：Backend：1本
差分：1行2本、記録対応拒否は維持
条件：提示なし/別Session
期待：404 JSON
既存：backend/tests/integration/api/sessions/test_execute.py:270 test_存在しない提示への回答を拒否する_reply_to_item_idが不存在なら404_AGENT_PRESENTATION_NOT_FOUNDをJSONで返す
999
既存：backend/tests/integration/api/sessions/test_execute.py:274 test_回答先を別Sessionから流用できない_reply_to_item_idが本人の別Session所属なら404_AGENT_PRESENTATION_NOT_FOUNDをJSONで返す
別SessionのItem401
旧予定：記載なし
変更：execution/insert_sessionの準備追随。274は既定ownerで_sessionを呼ぶので本体の引数編集は不要
編集先：backend/tests/support/turn_execution.py


### chat-execute-406 POST turns：NOT_ACCEPTABLE
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:632 SSE拒否
規則：エラー行1本
単位：Backend：1本
差分：1行2本、期待維持
条件：SSE拒否Accept
期待：406 JSON
既存：backend/tests/integration/api/sessions/test_execute.py:222 test_SSEを許可しない要求では受付を保存しない_Acceptがapplication_jsonだけなら406_NOT_ACCEPTABLEをJSONで返す
JSONのみ
既存：backend/tests/integration/api/sessions/test_execute.py:226 test_SSEの明示的拒否をワイルドカードで上書きしない_text_event_streamのq値0と全メディア許可を併記すると406_NOT_ACCEPTABLEをJSONで返す
q0/*
旧予定：記載なし
変更：execution準備のみ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-started POST turns：AGENT_SESSION_ALREADY_STARTED
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:533,633 初回再使用
規則：エラー行1本
単位：Backend：1本
差分：1行2本、期待維持
条件：初回再使用
期待：409、復旧後も再受付なし
既存：backend/tests/integration/api/sessions/test_execute.py:309 test_初回形式による会話の再開始を拒否する_初回入力済みSessionへmessageを再送すると409_AGENT_SESSION_ALREADY_STARTEDをJSONで返す
通常再使用
既存：backend/tests/integration/api/sessions/test_execute.py:324 test_中断した実行を復旧しても初回入力を再受付しない_running開始から331秒で初回messageを再送すると旧TurnをTURN_INTERRUPTEDへ確定して409_AGENT_SESSION_ALREADY_STARTEDを返す
331秒復旧/成功保持
旧予定：記載なし
変更：execution準備のみ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-running POST turns：TURN_IN_PROGRESS
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:634,483 回答競合
規則：エラー行1本、DB待機保証は結合
単位：Backend：1本
差分：1行2本、期待維持。ロック順序単体は別判断待ち
条件：同Session回答競合
期待：409/受付1回
既存：backend/tests/integration/api/sessions/test_execute.py:316 test_有効な実行中Turnへの追加実行を拒否する_running開始から330秒ちょうどなら409_TURN_IN_PROGRESSで既存Turnはrunningのままになる
330秒境界
既存：backend/tests/integration/api/sessions/test_execute.py:345 test_同じ提示への同時回答を一度だけ受け付ける_reply_to_item_id401へ承認を同時送信すると成功は1件で回答Turnは1件だけ増え業務実行は1回になる
業務待機中に2要求目409、DBロック待機の強制とは異なる
旧予定：記載なし
変更：execution準備のみ追随
編集先：backend/tests/support/turn_execution.py


### chat-execute-conflict POST turns：AGENT_PRESENTATION_CONFLICT
予定：変更 準備のみ
根拠：docs/specs/features/chat/API.md:635 古い/受付済み提示
規則：エラー行1本
単位：Backend：1本
差分：1行2本。最新failed/cancelledのAPI条件は不足だが今回新設しない
条件：古い/受付済み/最新failed・cancelled
期待：409/再受付なし
既存：backend/tests/integration/api/sessions/test_execute.py:294 test_古い提示への回答を拒否する_reply_to_item_id401より新しい未回答提示があれば409_AGENT_PRESENTATION_CONFLICTをJSONで返す
最新402
既存：backend/tests/integration/api/sessions/test_execute.py:301 test_受付済み提示への回答を再実行しない_reply_to_item_id401が回答済みなら409_AGENT_PRESENTATION_CONFLICTで業務実行0回になる
受付済み/業務0
旧予定：記載なし
変更：execution準備のみ追随。将来の条件補完/統合は今回対象から除外
編集先：backend/tests/support/turn_execution.py


### chat-execute-internal POST turns：INTERNAL_ERROR
予定：判断待ち
根拠：docs/specs/features/chat/API.md:636 受付確定前の障害
規則：Backend §14.2：エラー行1本
単位：Backend：1本
差分：370/414は受付後200であり代用不可
条件：受付commit前の未分類障害
期待：500共通JSON、成功/未受付を推測しない
旧予定：記載なし
変更：下記受付原子性と兼用する500 APIテストの追加を今回含むか承認を得る
編集先：backend/tests/integration/api/sessions/test_execute.py
編集先：backend/tests/support/turn_execution.py
未確定：不変仕様の既存不足の補完範囲と原子性の兼用計画の承認待ち

### chat-atomic-start POST turns：初回Turn/入力受付の原子性
予定：判断待ち
根拠：docs/specs/features/chat/API.md:483-486,516-523 初回受付Tx
規則：Backend §14.2：一括確定ごと1本。エラーと兼用可
単位：Backend：1本
差分：Repository結合はあり、API応答後別Txという規約のAPI保証はなし。DB準備/移行テストではない
条件：Turn等をDB反映後、入力保存/commit前に失敗
期待：別TxでTurn/入力/Session更新が前状態、startedなし
既存：backend/tests/integration/test_agent_record_repository.py:691 test_初回受付のロールバック_session_idが101へのcontent保存でDB例外を発生させるとTurn件数と入力件数は各0のままになる
DB before_cursor_executeでItem INSERT拒否、Repository直呼びと別Tx count。HTTP API未経由
旧予定：記載なし
変更：既存Repositoryテストを二重新設せず、HTTP経由のINTERNAL_ERROR行へ同じTx中途失敗・別Tx確認を移す/兼用する案を判断
変更：更新の一部反映と確定前失敗を観測し、入口を即例外にするMockで代用しない
編集先：backend/tests/integration/api/sessions/test_execute.py
編集先：backend/tests/support/turn_execution.py
編集先：backend/tests/integration/test_agent_record_repository.py
未確定：不変原子性の今回補完/移管範囲の承認待ち

### chat-atomic-accept POST turns：回答受付/新Turn/入力の原子性
予定：判断待ち
根拠：docs/specs/features/chat/API.md:483-486,519-523 回答受付Tx
規則：Backend §14.2：一括確定ごと1本
単位：Backend：1本
差分：accept正常・競合テストはあるが中途失敗rollbackのHTTPテストなし
条件：一部DB反映後、受付Tx確定前失敗
期待：受付済み状態/新Turn/回答入力が全て前状態、startedなし
旧予定：記載なし
変更：INTERNAL_ERROR行の同一観点の入力違いとして兼用可能性を確認。新しい独立エラーメソッドへ水増ししない
変更：応答後別Txで元提示の未受付とTurn/Item全状態を比較する計画
編集先：backend/tests/integration/api/sessions/test_execute.py
編集先：backend/tests/support/turn_execution.py
未確定：今回の既存不足補完範囲の承認待ち

### chat-atomic-complete POST turns：提示/completed同時確定の原子性
予定：判断待ち
根拠：docs/specs/features/chat/API.md:493-495,525-529 提示確定Tx
規則：Backend §14.2：一括確定ごと1本
単位：Backend：1本
差分：API414は入口例外なのでTx中途失敗証拠ではない
条件：一部反映後complete Tx失敗
期待：片方だけ確定せず、未保存提示イベントなし。finish成功/失敗の設計状態を区別
既存：backend/tests/integration/test_agent_record_repository.py:700 test_提示確定のロールバック_content保存でDB例外を発生させるとTurnのstatusはrunningでcompleted_atはNoneを保持し提示追加件数は0になる
Repository直呼び、Item INSERT拒否、別Tx読取。API finishの後続処理なし
旧予定：記載なし
変更：API終了保存失敗の既存行を変更して兼用可能か検討。complete失敗後finish成功ならfailedが正当でありrunning固定を誤移植しない
編集先：backend/tests/integration/api/sessions/test_execute.py
編集先：backend/tests/support/turn_execution.py
編集先：backend/tests/integration/test_agent_record_repository.py
未確定：今回の原子性保証移管範囲の承認待ち

### chat-atomic-finish GET history/POST turns：Turn/未終了Tool/未確定LLM終了の原子性
予定：判断待ち
根拠：docs/specs/features/chat/API.md:339-341,362,526-529 終了・復旧の一括確定
規則：Backend §14.2：一括確定する変更のまとまりごと1本
単位：Backend：1本
差分：復旧353は成功だけ、履歴431は読取失敗だけ。finish/復旧のまとまりを共有して1本と見る案。API別に増設するかは独断で確定しない
条件：終了更新の一部を反映後commit前失敗
期待：Turn/Tool/LLMの部分終了なし、既存成功結果不変
旧予定：記載なし
変更：GET INTERNAL_ERROR行と兼用し、中途終了失敗後の別Tx全状態を照合する案を確認
編集先：backend/tests/integration/api/sessions/test_get_history.py
編集先：backend/tests/support/session_reads.py
未確定：finish/復旧の一括確定単位と今回補完範囲の承認待ち

### chat-record-public SQL create/listとMemory createの公開定義/旧案の移行先
予定：判断待ち 準備追随と公開契約判断を分離
根拠：未確定
規則：内部処理表を公開定義へ補作しない
単位：Backend：本数未確定
差分：旧21/23の予定unitファイルは実在しない。関連する既存SQL137/198/211は既存として維持候補を明示。Memory独立create正常は未発見で追加可否は正本待ち
条件：user_id所有の空Session/ページ
期待：指定owner/空記録/検索条件
既存：backend/tests/integration/test_agent_record_repository.py:137 test_Sessionの空作成_company_idが1でmarketer_idが11でagentがprototypeなら同じ所有者と定義を保存しTurn件数は0になる
実DB旧owner/DTOとTurn・Item0。旧21に関連する実在テスト
既存：backend/tests/integration/test_agent_record_repository.py:198 test_Session一覧の定義絞り込み_agentがNoneならprototypeとresearchを返しprototypeならprototypeだけ返す
SQLの定義有無/他owner除外。旧23の関連既存
既存：backend/tests/integration/test_agent_record_repository.py:211 test_Session一覧のキーセットページング_同じupdated_atのidが101と102と103でlimitが2なら103と102を返しafter指定後は101を返す
SQL順序/次位置。旧23の関連既存
旧予定：#21 / #23 / #24
変更：旧21は既存SQL137の旧owner期待変更候補へ対応し、新しいSQL旧schemaテストを追加しない。r3旧認可475の削除と137の変更を区別
変更：公開定義が確定して独立単体を採用した場合も同じ意図を二重新設せず、137の維持/統合/移管方針を明示して承認を得る
変更：Fake単体を採用する場合はadd/add_allだけの固定・任意Role照会への一律21返却を避け、等価保存経路とSQL実抽出のAPI保証を区別する
編集先：backend/tests/integration/test_agent_record_repository.py
編集先：backend/tests/unit/harness/test_inmemory_agent_record_repository.py
編集先：backend/tests/unit/repositories/test_agent_record_repository.py
未確定：RecordStore実装の公開定義/物理例外表と旧21/23/24の単体追加/既存委譲判断。既存編集対象は特定済み

### chat-record-get get_session既存6本と公開定義
予定：判断待ち
根拠：未確定
規則：公開定義なしでは本数未確定
単位：Backend：本数未確定
差分：6本の実在対象は全対応。準備追随と旧認可条件の名称/期待変更は区別。r1/r2/r6/r7の認可拒否削除とも区別
条件：changes22/25は新規除外
期待：既存取得/不存在/定義の保証を区別
既存：backend/tests/integration/test_agent_record_repository.py:150 test_本人の会話情報を状態変更せず取得する_会社1と所有者11とprototypeが一致すればrunningの有無にかかわらず保存済みSession情報を返す
保存DTO/DB不変、直接expected SessionRecord:154
既存：backend/tests/integration/test_agent_record_repository.py:170 test_不存在の会話を参照できない_Sessionが存在しなければreasonがSESSION_NOT_FOUNDになる
不存在RecordError
既存：backend/tests/integration/test_agent_record_repository.py:191 test_指定した定義と異なる会話を参照できない_prototypeの会話をresearch指定で取得するとreasonがSESSION_NOT_FOUNDになる
定義不一致RecordError
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:21 test_本人の会話情報を状態変更せず取得する_会社1と所有者11とprototypeが一致すればrunningの有無にかかわらず保存済みSession情報を返す
保存情報/snapshot不変、直接Meta:23
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:39 test_不存在の会話を参照できない_Sessionが存在しなければreasonがSESSION_NOT_FOUNDになる
get_session_store/直接Meta41、不存在
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:66 test_指定した定義と異なる会話を参照できない_prototypeの会話をresearch指定で取得するとreasonがSESSION_NOT_FOUNDになる
get_session_store/直接Meta68、定義照合
旧予定：#22 / #25
変更：列挙6本の準備は追随。SQL150/Memory21の旧所有者条件の意味変更と例外型別整理は公開定義確認後
変更：新get_session正常・旧schema検査の追加なし。既存6本の削除は今回予定なし
編集先：backend/tests/integration/test_agent_record_repository.py
編集先：backend/tests/unit/harness/test_inmemory_agent_record_repository.py
未確定：get_session公開定義と旧条件を含む2名称/DTO期待変更、例外型別集約の確認待ち

### chat-conversation-new Conversation.new正常
予定：変更
根拠：docs/specs/harness/README.md:99-115,134-141,312 Conversation.new公開契約
規則：Backend §14.2：公開メソッド正常1本
単位：Backend：1本
差分：正常1本は実在する。新規追加ではなく本人ID伝達へ変更
条件：指定user_id/定義、会社なし
期待：同じowner/定義の空Session、Turn/Itemなし
既存：backend/tests/unit/harness/test_conversation.py:19 test_Sessionの新規作成_AgentDefinitionを指定すると定義名に紐づく空のSessionを返す
Inmemory実体、company/marketer比較、空記録
旧予定：#32
変更：RecordStore Fakeへ同一metaと定義名を渡すこと、返却同一性・owner user_id・空記録を検証。会社登録を前提にしない
編集先：backend/tests/unit/harness/test_conversation.py


### chat-conversation-list Conversation.list正常
予定：統合
根拠：docs/specs/harness/README.md:103,117-130 Conversation.list公開契約
規則：Backend §14.2：公開メソッド正常1本
単位：Backend：1本
差分：旧137は追加予定だったが正常3本が実在。公開正常1本へ統合できる
条件：meta.user_id、任意定義、limit/after
期待：条件引継ぎ、ページと次位置返却
既存：backend/tests/unit/harness/test_conversation.py:34 test_Session一覧の取得_定義を省略すると本人の全定義のSessionを返す
全定義・他owner除外、実Inmemory
既存：backend/tests/unit/harness/test_conversation.py:48 test_Session一覧の絞り込み_AgentDefinitionを指定すると一致するSessionだけを返す
prototype絞り込み
既存：backend/tests/unit/harness/test_conversation.py:63 test_Session一覧のページング_limitを超えるSessionがあると次ページの取得位置を返す
limit2とafter
旧予定：#137
変更：3本の条件/期待を1正常メソッド内の同観点入力違いへ対応
変更：Fake記録先へowner user_id・定義名/省略・limit・afterが維持され、取得ページが返ることを照合。条件組合せ数は承認時に確定
編集先：backend/tests/unit/harness/test_conversation.py


### chat-task-run Task.run正常
予定：変更
根拠：docs/specs/harness/README.md:512-515,575-584,312 Task.run公開契約
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：旧138は追加予定だがrun正常が実在。本人IDへの変更で対応
条件：認可済み空Session、user_id、初回入力
期待：同じmeta/sessionで受付・生成、TaskResult
既存：backend/tests/unit/harness/test_task.py:462 test_初回Turnの実行_作成済みSessionを指定すると同じSessionにTurnと入力を保存する
同じSession、Turn/入力/生成入力、旧meta
旧予定：#138
変更：本人user_idのmetaをstartへ渡し、生成contextへ同一meta/sessionを渡すことと結果を照合。会社/Role認可をFakeへ加えない
編集先：backend/tests/unit/harness/test_task.py


### chat-task-resume Task.resume正常/Terminal Metaと成功結果引継ぎ
予定：変更
根拠：docs/specs/harness/README.md:516,568-573,586-647,784-789 回答処理と後続生成
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：現テストは成功結果の意味内容を既に検証する。stash版のキー存在だけの検証へ後退させない
条件：保存済み承認提示、有効回答、user_id/session
期待：同じMetaでハンドラ実行、成功結果保存後に同じ結果で生成
既存：backend/tests/unit/harness/test_task.py:168 test_承認結果の引継ぎ_replyのapprovedがTrueなら保存結果のstatusはsucceededで内側のexecutedはTrueになる
181-187で生成のprocessing_result完全一致、198-201で保存JSON。同じmeta値の直接観測はなし
旧予定：#33
変更：ハンドラが受けたTerminalToolMeta.user_idとsession_idを直接観測し、入力本人/Sessionと一致させる
変更：保存済みterminal_reply_resultのstatus/succeeded・approved=true・内側message等を具体的な期待と照合
変更：生成境界でmessages JSONを解析しprocessing_result全意味内容が保存結果と期待成功値に一致することをassert。キー文字列があるだけで合格としない
変更：生成開始時点で成功結果が既に保存済みであることを観測。TaskResultと生成contextも確認
編集先：backend/tests/unit/harness/test_task.py


### chat-service-pending AgentService公開定義と全既存テストの編集対応
予定：判断待ち 準備追随と契約判断を分離
根拠：未確定
規則：公開定義/物理例外表なしに正常/例外本数を補完しない
単位：Backend：本数未確定
差分：全27既存メソッドを対応。共通準備は追随。旧期待変更/新31/型別整理は公開定義待ち。履歴の生成抑止とPOSTの旧追加期待を分離
条件：pending26-31
期待：本人Meta/既存取得・実行期待維持。新規導出は正本待ち
既存：backend/tests/unit/test_agent_service.py:92 test_Session作成の組み立て_authのcompany_idが1でmarketer_idが11なら同じmetaとprototype定義を渡し返却session_idは101になる
旧metaと空Session返却。旧26対応候補
既存：backend/tests/unit/test_agent_service.py:103 test_Session保存失敗の公開化_create_sessionでSQLAlchemyErrorが発生するとcodeはAGENT_SESSION_SAVE_FAILEDになる
DB例外→AppError、詳細非公開
既存：backend/tests/unit/test_agent_service.py:113 test_Session一覧の取得_cursorがNoneでlimitが20ならafterはNoneでprototypeの会話を取得する
旧Meta/条件/ページ。旧27対応候補
既存：backend/tests/unit/test_agent_service.py:125 test_Cursorの相互変換_cursorが2026年11月2日とidが102を表す場合は同じafterを渡しnext_afterのidが101からnext_cursorを生成する
cursor/after変換
既存：backend/tests/unit/test_agent_service.py:137 test_Cursorの検証_cursorがinvalidならcodeはINVALID_ARGUMENTになり一覧取得の呼出件数は0になる
AppError/一覧0
既存：backend/tests/unit/test_agent_service.py:145 test_初回入力の振り分け_session_idが101でpayloadのmessageが開始ならTaskのrunへ101と開始を渡す
run入力/返却、resume0
既存：backend/tests/unit/test_agent_service.py:156 test_回答の振り分け_payloadのreply_to_item_idが401でreplyのapprovedがTrueならTaskのresumeへ同じ回答を渡す
resume入力/返却、run0
既存：backend/tests/unit/test_agent_service.py:169 test_実行情報の注入_authのcompany_idが1でmarketer_idが11ならTaskのmetaも1と11で実行予算は200秒になる
旧Meta/200秒。旧28候補
既存：backend/tests/unit/test_agent_service.py:176 test_設定したステップ上限を実行予算へ渡す_agent_max_stepsが3ならTaskへ渡す予算のmax_stepsも3
設定→budget3
既存：backend/tests/unit/test_agent_service.py:184 test_通知先の接続_event_sinkに指定した通知先をTaskへ渡しexecuteの返却値はTaskが返したTaskResultと等しくなる
factory(sink)/返却同一性
既存：backend/tests/unit/test_agent_service.py:191 test_初回文章の正規化_messageが前後空白付きの開始ならTaskへ渡すmessageは開始になる
空白除去
既存：backend/tests/unit/test_agent_service.py:197 test_初回文章の空欄拒否_messageが空白だけならcodeはINVALID_ARGUMENTでTaskの呼出件数は0になる
AppError/実行0
既存：backend/tests/unit/test_agent_service.py:206 test_初回文章の上限検証_messageが4001文字ならcodeはINVALID_ARGUMENTでTaskの呼出件数は0になる
AppError/実行0
既存：backend/tests/unit/test_agent_service.py:215 test_入力形式の排他検証_payloadにmessageとreply_to_item_idが401の回答が併存するとcodeはINVALID_ARGUMENTでTaskの呼出件数は0になる
排他/AppError/実行0
既存：backend/tests/unit/test_agent_service.py:226 test_AgentServiceのhistoryはTaskを生成せず取得済みUserViewを返す_session_idが101でlimitが20でbefore_turn_numberが3で期待Turnが200なら1回の取得で更新通知も返す
旧Meta/取得1/同期/Task生成0。旧29候補
既存：backend/tests/unit/test_agent_service.py:242 test_AgentServiceのhistoryは所有者照合と復旧の順序を維持する_session_idが101なら所有者確認と復旧の完了後にRecordStoreから取得しTask生成は0回になる
owner→recovery→history、生成0
既存：backend/tests/unit/test_agent_service.py:268 test_入力受付前の復旧_session_idが101なら所有者確認と復旧の完了後にTaskのrunを呼ぶ
owner→recovery→run
既存：backend/tests/unit/test_agent_service.py:293 test_表示対象の選別_itemsにterminal_resultとassistant_messageとtool_resultがある場合はterminal_resultだけを表示対象にする
公開種別/本文
既存：backend/tests/unit/test_agent_service.py:308 test_履歴による実行中判定_session_idが101でexecutionのstatusがrunningなら履歴とturn_idが203の実行情報を返す
ページ外execution
既存：backend/tests/unit/test_agent_service.py:318 test_履歴による正常終了判定_executionのstatusがidleで最新Turnがcompletedなら保存済みの最新提示を返す
idle/保存提示/生成0
既存：backend/tests/unit/test_agent_service.py:328 test_履歴による失敗判定_executionのstatusがidleで最新Turnがfailedなら保存済み業務結果と公開エラーを返す
保存成功と公開失敗
既存：backend/tests/unit/test_agent_service.py:342 test_Session参照エラーの公開化_session_idが101でreasonがSESSION_NOT_FOUNDならcodeはAGENT_SESSION_NOT_FOUNDになる
AppError/履歴0/復旧0/生成0。旧30候補
既存：backend/tests/unit/test_agent_service.py:355 test_提示参照エラーの公開化_reply_to_item_idが401でreasonがPRESENTATION_NOT_FOUNDならcodeはAGENT_PRESENTATION_NOT_FOUNDになる
AppError/同resume
既存：backend/tests/unit/test_agent_service.py:365 test_古い提示の公開化_reply_to_item_idが401でreasonがPRESENTATION_CONFLICTならcodeはAGENT_PRESENTATION_CONFLICTになる
AppError code
既存：backend/tests/unit/test_agent_service.py:375 test_実行中競合の公開化_session_idが101でreasonがTURN_IN_PROGRESSならcodeはTURN_IN_PROGRESSになる
AppError code
既存：backend/tests/unit/test_agent_service.py:385 test_初回重複の公開化_session_idが101でreasonがSESSION_ALREADY_STARTEDならcodeはAGENT_SESSION_ALREADY_STARTEDになる
AppError code/run1
既存：backend/tests/unit/test_agent_service.py:395 test_回答検証エラーの公開化_replyのapprovedが文字列のtrueでValidationErrorになるとcodeはINVALID_ARGUMENTになる
ValidationError→AppError
旧予定：#26 / #27 / #28 / #29 / #30 / #31
変更：全27本の共通準備を追随。旧属性assert92/113/169/226は個別候補
変更：historyのTask生成0はUSER_VIEW_BUILDER158-160/Harness28,32の明示された既存保証として維持。30は既存342へ対応、新31はService公開定義確認後
変更：executeを採用する場合の必須範囲はAPI478-483/512-519の認可前run/resume/復旧・受付抑止。Task/Runner/モデル構築0を新規追加しない。旧31のruntimeを呼ばないを構築0へ読み替えない
編集先：backend/tests/unit/test_agent_service.py
未確定：Service公開定義/物理例外表・旧期待変更・新31/型別整理。POST構築抑止の旧追加期待は別保留

### chat-di-pending DI公開契約と既存2本の編集対応
予定：判断待ち
根拠：未確定
規則：公開関数定義なしでは必要本数未確定
単位：Backend：本数未確定
差分：既存34/42の構築0観測は実在するが、公開DI契約未定義。旧38のruntime作成0、旧45のTask生成0とも別の観測である
条件：changes34新規除外
期待：既存テストの保証を保持する候補。APIでの必須構築数assertへ転用しない
既存：backend/tests/unit/api/test_container.py:34 test_会話Serviceの構築が実行用依存を先行生成しない_build_agent_serviceを呼んでもモデルとRunnerとTaskの生成は0回になる
runtime_buildersの3生成境界0。モジュール共通AUTH/SESSIONを読み込む
既存：backend/tests/unit/api/test_container.py:42 test_空Sessionの作成が実行用依存を必要としない_create_sessionを呼ぶと本人のmetaとprototype定義で会話を作成しモデルとRunnerとTaskの生成は0回になる
旧Meta2属性assert52と生成0
旧予定：#34
変更：共通準備を追随。既存42のMeta期待と既存2本の配置/最終本数は公開契約確認後。今回既存テストの無断削除なし
変更：旧38/runtime作成0と旧45/Task生成0の追加期待の意味と採否を確認するまで、APIにTask/Runner/モデル構築0を新規必須assertとして追加しない
変更：Runner/モデルを各別に構築0とする拡張は不採用。既存DIテストがあることを新しいAPI契約の根拠にしない
編集先：backend/tests/unit/api/test_container.py
未確定：DI個別公開契約、既存配置/旧Meta期待、旧38・45の構築抑止期待の採否

### chat-request-auth 要求中の認可維持
予定：範囲外
根拠：docs/specs/features/chat/API.md:18 認可の有効範囲
規則：Backend §14.2：共通記述だけで独立正常行を増やさない
単位：独立追加の導出なし
差分：旧changes46の除外を維持。新規独立本数0は契約が不要という意味ではない
条件：要求途中に本人状態/Role変更
期待：同じ要求は入口の認可結果、次要求から反映
旧予定：#46
変更：共通認可をlogin一次所有へ依存。既存API正常/拒否行の期待として扱う


### chat-userview-load UserViewBuilder.load正常
予定：変更
根拠：docs/specs/features/chat/modules/USER_VIEW_BUILDER.md:46,55-84,153 認可済み履歴の取得
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：旧会社/Role metaから認可済みuser_idへ更新。旧案に欠ける今回関連変更
条件：user_id meta/agent/session/limit/before
期待：1回取得、Builder返却、build追加取得0
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:49 test_UserViewBuilderのloadは取得条件を維持して1回だけ取得する_company_idが1でmarketer_idが11でagentがprototypeでsession_idが101でlimitが20でbefore_turn_numberが3なら取得済みBuilderを返しbuildでは追加取得しない
引数完全一致、build後も1回、他history0、DTOと同期結果
旧予定：記載なし
変更：名前と準備をuser_idへ変更し同一meta引継ぎを確認、認可をBuilderへ追加しない
編集先：backend/tests/unit/domain/agent/view/test_user_view_builder.py


### chat-userview-recorderror UserViewBuilder.load RecordError
予定：判断待ち
根拠：docs/specs/features/chat/modules/USER_VIEW_BUILDER.md:83,149-156 不存在/記録対応不整合
規則：Backend §14.2は物理例外型ごと1本。一方設計確認節は同じ型を2独立メソッドと指定
単位：Backend：本数未確定
差分：所有者拒否は記録対応不整合へ置換が必要。2本固定の設計確認節と規約の1型1本が衝突
条件：Session不存在、記録対応不整合
期待：同じRecordErrorとreasonを保持し空履歴に置換しない
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:70 test_UserViewBuilderのloadは会話未存在の取得拒否を空履歴へ置き換えない_会話がありませんのRecordErrorがSESSION_NOT_FOUNDなら同じ例外を送出する
RecordError同一性、呼出し条件
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:83 test_UserViewBuilderのloadは所有者不一致の取得拒否を空履歴へ置き換えない_所有者が異なりますのRecordErrorがSESSION_NOT_FOUNDなら同じ例外を送出する
Fakeが所有者拒否を送出、同じ型/同じreason。実認可の検証ではない
旧予定：記載なし
変更：所有者拒否Fakeと名称を記録整合性失敗へ変更する必要性を記録
変更：原則1メソッドへ統合し条件をparamに残す案を提示。設計の4メソッド指定を独断で無効化しない
変更：不整合reasonの新しいコードを独断で追加しない
編集先：backend/tests/unit/domain/agent/view/test_user_view_builder.py
未確定：USER_VIEW_BUILDER149-156/Harness README32の4本指定と1物理型1本規約の優先確認、具体的不整合reasonの確認待ち

### chat-userview-storage UserViewBuilder.load OSError
予定：変更 準備のみ
根拠：docs/specs/features/chat/modules/USER_VIEW_BUILDER.md:84,156 取得障害
規則：物理型1本
単位：Backend：1本
差分：期待維持、meta準備だけ変更
条件：OSError
期待：同一例外/空履歴なし
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:96 test_UserViewBuilderのloadは取得障害を空履歴へ置き換えない_履歴取得失敗のOSErrorが発生したら同じ例外を送出する
同一OSError/条件
旧予定：記載なし
変更：SESSION/_historyと直接TaskRunMeta100を追随、例外同一性維持
編集先：backend/tests/unit/domain/agent/view/test_user_view_builder.py


### chat-agentview-load AgentViewBuilder.load正常
予定：変更
根拠：docs/specs/features/chat/modules/AGENT_VIEW_BUILDER.md:45,57-71 同じcontextで取得
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：user_id Metaの準備・名称へ変更
条件：Serviceの認可済みcontext
期待：同一context1回、Builder、追加取得なし
既存：backend/tests/unit/harness/test_agent_view_builder.py:49 test_AgentViewBuilderのloadは同じ実行contextで1回だけ取得する_company_idが1でmarketer_idが11でsession_idが101でturn_idが201なら取得済みBuilderを返しbuildでは追加取得しない
is context、1回、SDK結果、他取得0
旧予定：記載なし
変更：context.meta.user_idで準備し同一context取得を維持
編集先：backend/tests/unit/harness/test_agent_view_builder.py


### chat-agentview-error AgentViewBuilder.load RecordError
予定：変更
根拠：docs/specs/features/chat/modules/AGENT_VIEW_BUILDER.md:78 記録対応失敗
規則：Backend §14.2：物理型1本
単位：Backend：1本
差分：所有範囲取得拒否という旧意味から記録対応不整合へ変更。物理型は同じ
条件：Session/Turn/Item対応不整合
期待：同じRecordErrorとreason
既存：backend/tests/unit/harness/test_agent_view_builder.py:75 test_AgentViewBuilderのloadは取得拒否を空履歴へ置き換えない_SESSION_NOT_FOUNDのRecordErrorが発生したら同じ例外を送出する
Fake RecordError同一性、同context、他取得0
旧予定：記載なし
変更：user_id Metaへ移行、Fake例外の意味/名称を記録対応失敗へ変更。reason具体値は設計確認後に決める
編集先：backend/tests/unit/harness/test_agent_view_builder.py
未確定：新しいreasonコードを補完する承認はない。既存値維持可否を確認

### chat-agentview-storage AgentViewBuilder.load OSError
予定：変更 準備のみ
根拠：docs/specs/features/chat/modules/AGENT_VIEW_BUILDER.md:79,134 取得障害
規則：物理型1本、確認節OSError指定
単位：Backend：1本
差分：期待維持
条件：OSError
期待：同一例外/空履歴なし
既存：backend/tests/unit/harness/test_agent_view_builder.py:89 test_AgentViewBuilderのloadは取得障害を空履歴へ置き換えない_履歴取得失敗のOSErrorが発生したら同じ例外を送出する
同一例外/取得1
旧予定：記載なし
変更：直接context/TaskRunMeta93を追随
編集先：backend/tests/unit/harness/test_agent_view_builder.py


### chat-builder-build 両Builder.buildの既存保証
予定：変更 準備のみ
根拠：docs/specs/features/chat/modules/USER_VIEW_BUILDER.md:102-149 build維持
規則：公開正常1本の原則と既存build維持指定の最終本数は未確定
単位：Backend：本数未確定
差分：User build14本はF-userview経由の準備変更、Agent build11本は編集なしの周辺参照。既存分割の一括整理は今回保留
条件：取得済みDTO
期待：選定/保存本文/公開変換の期待維持
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:109 test_UserViewBuilderのbuildは利用者向け記録だけを公開する_user_messageとterminal_resultとterminal_reply_resultと内部生成と通常Tool記録があれば公開するのは最初の3種類になる
公開3種DTO完全一致
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:139 test_UserViewBuilderのbuildは未完了Turnの確定提示を公開しない_statusがrunningかfailedかcancelledならterminal_resultを公開Itemに含めない
3statusで提示除外
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:153 test_UserViewBuilderのbuildはItemの保存情報を保持する_item_idが401と405でitem_numberが1と5で作成時刻が30秒差なら同じIDと番号と日時とcontentを返す
保存番号/日時/本文
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:170 test_UserViewBuilderのbuildは業務失敗をTurn自体の失敗にしない_Turnがcompletedで回答処理結果がfailedとDEMO_ACTION_FAILEDなら結果JSONを保持しTurnのerrorはNoneになる
completed/None/失敗結果
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:181 test_UserViewBuilderのbuildは後続失敗でも業務成功を保持する_回答処理結果がsucceededでTurnがfailedとEXECUTION_FAILEDなら成功結果とAGENT_EXECUTION_FAILEDを両方返す
業務成功/Turn失敗の両立
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:191 test_UserViewBuilderのbuildはページ外の実行状態を保持する_ページ内Turnが201でexecutionがrunningとturn_idが203なら実行状態をrunningと203のまま返す
ページ外execution
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:200 test_UserViewBuilderのbuildはページ情報を保持する_has_moreがTrueならUserViewのhas_moreもTrueになる
has_more
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:208 test_UserViewBuilderのbuildは空履歴でもSession情報を保持する_session_idが101でturnsとitemsが空なら同じSession情報と空のturnsを返す
Session/空/idle
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:220 test_UserViewBuilderのbuildは実行失敗を公開エラーへ変換する_error_codeがEXECUTION_FAILEDならAGENT_EXECUTION_FAILEDと共通メッセージとretryableがFalseを返す
公開実行失敗
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:228 test_UserViewBuilderのbuildは時間上限を公開エラーへ変換する_error_codeがTIME_LIMIT_EXCEEDEDならTURN_TIME_LIMIT_EXCEEDEDと共通メッセージとretryableがFalseを返す
時間上限
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:236 test_UserViewBuilderのbuildは回数上限を公開エラーへ変換する_error_codeがSTEP_LIMIT_EXCEEDEDならTURN_STEP_LIMIT_EXCEEDEDと共通メッセージとretryableがFalseを返す
ステップ上限
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:244 test_UserViewBuilderのbuildは中止を公開エラーへ変換する_statusがcancelledでerror_codeがEXECUTION_CANCELLEDならTURN_CANCELLEDと共通メッセージとretryableがFalseを返す
中止
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:252 test_UserViewBuilderのbuildは中断を公開エラーへ変換する_error_codeがTURN_INTERRUPTEDなら同じ公開コードと共通メッセージとretryableがFalseを返す
中断
既存：backend/tests/unit/domain/agent/view/test_user_view_builder.py:260 test_UserViewBuilderのbuildは返却contentから保存原本を保護する_messageが開始の返却contentを変更しても原本と次のbuild結果のmessageは開始のままになる
コピー/再build不変
既存：backend/tests/unit/harness/test_agent_view_builder.py:145 test_AgentViewBuilderのbuildは原回答と処理結果を対応付ける_参照先がともに401で結果のexecutedがTrueなら原回答のJSONにprocessing_resultを付けて返す
編集なしの代表参照。Agent build11本はMeta/SessionRecordを構築せず全て今回編集範囲外
既存：backend/tests/unit/harness/test_agent_view_builder.py:206 test_AgentViewBuilderのbuildは原回答と処理結果の参照不一致を拒否する_原回答の参照先が401で処理結果の参照先が999ならValueErrorになる
編集なしの代表例外参照
旧予定：記載なし
変更：列挙User14本の共通SESSION/_historyだけ追随、期待/メソッド/ケース維持。Agent buildへの編集予定はない
編集先：backend/tests/unit/domain/agent/view/test_user_view_builder.py


### chat-terminal-common Terminal共通Meta/ハンドラ
予定：変更 準備のみ
根拠：docs/specs/harness/README.md:568-573,784-789 共通Meta
規則：公開正常/型別本数を具象定義なしに補完しない
単位：Backend：本数未確定
差分：変更対象9本を全列挙。他10本はMetaなしの構築/DTO検証で編集予定なし。新規例外ケースなし
条件：user_id/session_id
期待：既存提示/回答期待維持
既存：backend/tests/unit/harness/test_terminal_tools.py:23 test_Confirmは提示時に業務を実行せず成果物を保持する_valueがoriginalなら実行0回でartifactのvalueはoriginalかつpreviewはNoneになる
業務0/提示保持、直接Meta:32
既存：backend/tests/unit/harness/test_terminal_tools.py:38 test_Confirmの提示モデルはpreview省略時にNoneを補う_artifactのvalueがoriginalでpreviewを省略すると明示的にNoneを指定した提示モデルと一致する
preview Noneのモデル一致、直接Meta:44
既存：backend/tests/unit/harness/test_terminal_tools.py:49 test_Confirmは未承認時に業務を実行しない_approvedがFalseで理由が前後空白を含む修正なら実行0回で元の成果物と理由の修正を返す
業務0/理由/成果物、Meta:58
既存：backend/tests/unit/harness/test_terminal_tools.py:69 test_Confirmは承認時に保存済み入力で業務を実行する_valueがoriginalでapprovedがTrueなら同じ入力とmetaで1回実行してexecutedがTrueの結果を返す
同一入力/Metaと成功JSON、Meta:78
既存：backend/tests/unit/harness/test_terminal_tools.py:116 test_AskUserは見出しを正規化して提示する_見出しが前後空白を含む方針を確認させてくださいなら前後空白を除去して提示する
title正規化、Meta:124
既存：backend/tests/unit/harness/test_terminal_tools.py:129 test_AskUserは推奨回答を保存済み質問と選択肢へ対応付ける_choiceがrecommendedなら質問は方針はで回答はAになる
保存label A、Meta:137
既存：backend/tests/unit/harness/test_terminal_tools.py:147 test_AskUserは自由記述の前後空白だけを除去する_textが前後空白と途中改行を含む本文と改行なら前後空白を除去して途中改行を保持する
自由記述の内部改行、Meta:155
既存：backend/tests/unit/harness/test_terminal_tools.py:212 test_Chatのhandle_outputは提示本文を加工せず保持する_contentが前後空白と改行を含むcodeと本文なら元の文字列をそのまま提示する
提示本文、Meta:214
既存：backend/tests/unit/harness/test_terminal_tools.py:220 test_Chatのhandle_replyは回答本文を加工せず返す_contentが前後空白と改行を含む追加と文章ならReplySucceededのresultに元の回答を保持する
ReplySucceeded/本文、Meta:222
旧予定：記載なし
変更：列挙9本の直接TerminalToolMetaをuser_id/session_idへ追随。期待/ケース維持。Task33の引継ぎ観測は別行
編集先：backend/tests/unit/harness/test_terminal_tools.py
未確定：具象ハンドラ/DTOの最終本数整理は公開定義確認待ち。準備変更対象は確定

### chat-fe-operations チャット画面：提供操作一覧の導出
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:18-39 表示すべき項目（提供操作一覧なし）
規則：Frontend §21.2：提供操作一覧の1行1case、API有無に応じ通信も検証
単位：画面：未確定
差分：frontend/features/chatに実画面結合テストなし。Node helperテストは代用不可。今回SCREEN_DESIGN自体の変更なし
条件：画面設計は項目定義のみ、操作行とAPI有無未定義
期待：独断で項目表18行を操作18ケースに置換しない
旧予定：記載なし
変更：提供操作一覧とAPI有無、今回UI影響に含む操作を確定してから行ごと1ケースを計画
変更：表示/カード選択だけで作成しない、初回ID引継ぎ、再確認GETのみ等を勝手に独立ケース追加しない
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：画面の提供操作行が未定義、今回UI変更範囲の合意待ち

### chat-fe-list-error 画面：会話一覧の取得失敗
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:45 一覧失敗
規則：Frontend §21.2：明示エラー1行1ケース
単位：画面：1ケース
差分：実画面描画テストなし、既存不変エラー
条件：会話一覧取得失敗
期待：一覧内の取得失敗/再試行、追加時は表示済み行保持
旧予定：記載なし
変更：今回補完範囲を承認後、通信境界エラーで実画面UIと保持行を検証
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：初回/追加など1行内の具体条件と今回補完範囲の承認待ち

### chat-fe-reload-error 画面：履歴の読み直し失敗
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:46 履歴再取得失敗
規則：Frontend §21.2：1行1ケース
単位：画面：1ケース
差分：Node1044はQuery cacheだけで画面検証なし
条件：履歴の読み直し失敗
期待：会話領域に再確認、入力保持、破棄した旧範囲へ戻さない
旧予定：記載なし
変更：承認後に実画面を描画し通信境界失敗とUI/下書き保持を照合
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：不変画面不足の今回補完範囲と具体条件待ち

### chat-fe-question-error 画面：返答の元質問取得不可
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:47 元質問未復元
規則：Frontend §21.2：1行1ケース
単位：画面：1ケース
差分：Node1328はVMだけ
条件：元質問取得不可
期待：該当履歴行に復元待ち/未復元、質問再取得、本文補作なし
旧予定：記載なし
変更：承認後に実画面と通信境界で未復元案内/再取得を確認
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：1行内の具体状態と今回補完範囲待ち

### chat-fe-limit-error 画面：入力上限超過
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:48 文章/自由入力/理由上限
規則：Frontend §21.2：1行1ケース、独断で入力種類ごとに分割しない
単位：画面：1ケース
差分：Node587の関数境界値は画面保証なし
条件：文章/自由入力/理由が上限超過
期待：関連欄の不備、本文保持、送信停止、重複エラーなし
旧予定：記載なし
変更：代表入力を独断で選ばず確認後、画面入力・関連エラーと通信0を検証
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：どの入力条件を1ケースに対応させるかと今回補完範囲待ち

### chat-fe-before-error 画面：受付前エラー
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:49 受付前不備
規則：Frontend §21.2：1行1ケース
単位：画面：1ケース
差分：Node637/1112/1138はReducerだけ
条件：受付前のエラー
期待：入力付近の具体的不備、下書き保持して訂正可
旧予定：記載なし
変更：承認後、通信モックでAPIエラーを再現し画面の保持/訂正可能を検証
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：具体的エラー条件と今回補完範囲待ち

### chat-fe-unknown-error 画面：切断/状態確認失敗
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:50 状態不明
規則：Frontend §21.2：1行1ケース
単位：画面：1ケース
差分：Node226/702/1351は内部状態/関数だけ
条件：切断または状態確認失敗
期待：末尾に状態不明/再確認、履歴/入力保持、回答ロック、自動POST0
旧予定：記載なし
変更：承認後、実画面UIロックと再確認GET/POST再送0を通信境界で確認
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：1行の具体条件と今回補完範囲待ち

### chat-fe-after-error 画面：回答受付後の後続失敗
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:51 受付後失敗
規則：Frontend §21.2：1行1ケース
単位：画面：1ケース
差分：Node132/1277は内部selector、描画なし
条件：回答受付確定後に後続失敗
期待：失敗案内、受付済み意思/本文/保存結果保持
旧予定：記載なし
変更：承認後、実画面で失敗案内と受付済み意思/本文/保存結果の保持、回答再有効化なしを確認
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：具体Terminal/失敗応答と今回補完範囲待ち

### chat-fe-unsupported 画面：未知の提示/非対応内容
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:52 非対応提示
規則：Frontend §21.2：1行1ケース
単位：画面：1ケース
差分：Node442のparserでは回答UI非表示を保証しない
条件：未知の提示/非対応内容
期待：閲覧用案内、回答なし
旧予定：記載なし
変更：承認後、通信モックの未知提示を実画面で確認
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：未知名/非null preview等の具体条件と今回補完範囲待ち

### chat-fe-diagram 画面：図の構文/描画失敗
予定：判断待ち
根拠：docs/specs/features/chat/SCREEN_DESIGN.md:53 図失敗
規則：Frontend §21.2：1行1ケース
単位：画面：1ケース
差分：実画面テストなし。今回変更なし
条件：図の構文/描画失敗
期待：該当ブロックに元コードと状態、前後本文保持
旧予定：記載なし
変更：承認後に指定の図失敗を画面で再現し前後本文と元コードを確認
編集先：frontend/features/chat/tests/chat.integration.test.tsx
未確定：具体失敗条件と今回補完範囲待ち

### chat-fe-node 既存Nodeテストの保証境界（編集なしの代表参照）
予定：維持
根拠：docs/development/FRONTEND_CODING_STANDARDS.md:1499-1519 実画面と内部単体
規則：内部単体を画面結合の代替としない
単位：画面：未確定
差分：英語titleと内部単体の既存問題を記録。今回編集対象なし、画面結合としての計数0
条件：parser/reducer/selector/Query loader/verification直接呼出し
期待：データ/内部状態の限定保証、DOM/実UI操作/通信から画面の保証なし
既存：frontend/tests/chat-terminals.test.mjs:132 answer acceptance is final even if the following Turn fails or is cancelled
Reducer/selectorのみ
既存：frontend/tests/chat-terminals.test.mjs:961 a history gap clears pages before a fresh GET, preserves drafts, and rejects late old pages
cache/loader callbackのみ
既存：frontend/tests/chat-terminals.test.mjs:1277 resolved results survive later generation failure without duplicating user decisions
VM/文字列重複数のみ
既存：frontend/tests/chat-terminals.test.mjs:1351 verification polls latest history only, stops on errors, and cancellation interrupts the wait
verification/callbackのみ
旧予定：記載なし


### chat-retired-r1 旧r1 SQL他所有者get_session拒否
予定：削除
根拠：docs/specs/harness/README.md:134-141 runtime認可廃止
規則：変更後に廃止された認可のテストを削除、API404へ移管
単位：独立追加の導出なし
差分：削除対象が現ツリーに実在。旧targets30/31はpending、42/44が認可保証を所有
条件：別所有者
期待：認可はService/API
既存：backend/tests/integration/test_agent_record_repository.py:177 test_同じ会社でも他人の会話を参照できない_所有者11の会話を所有者12で取得するとreasonがSESSION_NOT_FOUNDになる
旧記録層所有者拒否
旧予定：#r1
変更：この旧認可テストを削除予定、API404の42/44へ対応。新get_session受理テストへ機械的置換しない
編集先：backend/tests/integration/test_agent_record_repository.py


### chat-retired-r2 旧r2 SQL会社meta不一致拒否
予定：削除
根拠：docs/specs/harness/README.md:134-141,312 会社必須条件除去
規則：廃止契約のテスト削除
単位：独立追加の導出なし
差分：旧targets21/30。会社不一致meta受理の独立新規テストは導出しない
条件：meta会社違い
期待：共通metaから会社を除去
既存：backend/tests/integration/test_agent_record_repository.py:184 test_所属会社の異なる認証情報では会話を参照できない_所有者11の所属が会社1でmetaが会社2ならreasonがSESSION_NOT_FOUNDになる
meta会社2拒否
旧予定：#r2
変更：会社meta拒否を削除、会社不要の正常責務は公開定義確認後21へ対応
編集先：backend/tests/integration/test_agent_record_repository.py


### chat-retired-r3 旧r3 SQL作成時所属照合
予定：削除
根拠：docs/specs/harness/README.md:134-141,724 指定user_idで作成
規則：廃止認可テスト削除
単位：独立追加の導出なし
差分：旧target21は公開定義保留、廃止自体は明確
条件：作成時の会社meta違い
期待：共通記録は所属会社を認可しない
既存：backend/tests/integration/test_agent_record_repository.py:475 test_実行者の所属会社照合_marketer_idが11の所属company_idが1なのにmetaのcompany_idが2ならRecordErrorでSession追加件数は0になる
create_session拒否
旧予定：#r3
変更：旧会社照合拒否を削除。Roleなし所有者正常は21確認後の計画へ
編集先：backend/tests/integration/test_agent_record_repository.py


### chat-retired-r4 旧r4 SQL session_history他人拒否
予定：削除
根拠：docs/specs/harness/README.md:141,735 認可済み履歴
規則：認可テストをAPIへ移管
単位：独立追加の導出なし
差分：旧30保留、42に認可保証を移管
条件：他人履歴
期待：Service認可、記録対応確認は維持
既存：backend/tests/integration/test_agent_record_repository.py:484 test_session_historyは他人の会話を取得できない_session_idが101の所有marketer_idが11で取得者が12ならreasonはSESSION_NOT_FOUNDになる
所有者でRecordError
旧予定：#r4
変更：旧拒否を削除しAPI42の実Service拒否と履歴/復旧0へ対応
編集先：backend/tests/integration/test_agent_record_repository.py


### chat-retired-r5 旧r5 SQL start他人拒否
予定：削除
根拠：docs/specs/harness/README.md:141,726 認可済み初回受付
規則：認可テストをAPIへ移管
単位：独立追加の導出なし
差分：旧31保留、44へ移管
条件：他人Session初回
期待：Service認可、定義/未実行照合は維持
既存：backend/tests/integration/test_agent_record_repository.py:494 test_startは他人の会話へ初回入力を受け付けない_session_idが101の所有marketer_idが11で実行者が12ならreasonはSESSION_NOT_FOUNDでTurnとItemは増えない
他人start拒否
旧予定：#r5
変更：API44の初回入力認可拒否へ対応。定義照合504/未実行511を同時削除しない
編集先：backend/tests/integration/test_agent_record_repository.py


### chat-retired-r6 旧r6 Memory他所有者get_session拒否
予定：削除
根拠：docs/specs/harness/README.md:134-141 メモリ認可廃止
規則：廃止契約削除
単位：独立追加の導出なし
差分：旧30保留、42へ移管
条件：別所有者
期待：Service/API認可
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:46 test_同じ会社でも他人の会話を参照できない_所有者11の会話を所有者12で取得するとreasonがSESSION_NOT_FOUNDになる
他人取得拒否
旧予定：#r6
変更：この拒否を削除、API42へ対応
編集先：backend/tests/unit/harness/test_inmemory_agent_record_repository.py


### chat-retired-r7 旧r7 Memory会社meta不一致拒否
予定：削除
根拠：docs/specs/harness/README.md:134-141,312 メモリ会社不要
規則：廃止契約削除
単位：独立追加の導出なし
差分：旧target24、正常追加本数は公開定義保留
条件：meta会社違い
期待：user_id所有だけ
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:56 test_所属会社の異なる認証情報では会話を参照できない_所有者11の所属が会社1でmetaが会社2ならreasonがSESSION_NOT_FOUNDになる
会社2拒否
旧予定：#r7
変更：旧会社拒否削除、会社なし所有者正常の必要性を24判断へ残す
編集先：backend/tests/unit/harness/test_inmemory_agent_record_repository.py


### chat-retired-r8 旧r8 Memory start他人拒否
予定：削除
根拠：docs/specs/harness/README.md:141,726 メモリ初回認可廃止
規則：廃止認可をAPIへ移管
単位：独立追加の導出なし
差分：旧31保留、44へ移管
条件：別所有者初回
期待：API/Service拒否
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:171 test_初回受付の所有者照合_別所有者のSessionを指定すると記録を変更せず拒否する
他人start拒否/snapshot不変
旧予定：#r8
変更：認可拒否を削除。定義184/競合197の保証は維持
編集先：backend/tests/unit/harness/test_inmemory_agent_record_repository.py


### chat-retired-r9 旧r9 Task他社回答拒否
予定：削除
根拠：docs/specs/harness/README.md:134-141,516,568-573 Taskの認可廃止
規則：廃止認可をAPIへ移管
単位：独立追加の導出なし
差分：旧31保留、44回答認可へ移管
条件：会社/実行者を変えた回答
期待：APIで認可、Taskは認可済み記録を処理
既存：backend/tests/unit/harness/test_task.py:422 test_Taskは別会社の実行者からの回答を拒否する_会社1と実行者1の提示へ会社2と実行者2で回答するとRecordErrorになりTurnと業務実行とClient開始は増えない
会社2/実行者2のRecordError、業務0/Turn不変/Client不増
旧予定：#r9
変更：この認可拒否を削除しAPI44回答条件で保証。Taskの提示対応/未受付/型検証は維持
編集先：backend/tests/unit/harness/test_task.py


### chat-task-existing-exceptions Task/RecordStore/AgentToolの既存保証と全準備変更対象
予定：変更 準備のみ
根拠：docs/specs/harness/README.md:134-141,485-739 記録整合性とrun/resume
規則：公開定義/例外表の最終本数は未確定。既存条件を維持して準備だけ追随
単位：Backend：本数未確定
差分：Task20/Memory8/SQL41/AgentTool8の変更対象を全列挙。Task残り3本、Memory残り6本、SQL残り11本は専用行へ全対応。ここでの準備追随は既存型別本数の確定や統合承認ではない
条件：既存例外/記録整合性/生成寿命
期待：非認可の既存期待維持
既存：backend/tests/unit/harness/test_task.py:244 test_Taskは確定した業務失敗を保存して後続生成へ渡す_codeがDEMO_ACTION_FAILEDならfailedの結果Itemを生成前に保存してLLMへ渡し次の提示成功時はTurnがcompletedになる
生成前保存/結果本文/通知/completed
既存：backend/tests/unit/harness/test_task.py:275 test_Taskは業務失敗を処理済みの提示への再回答を拒否する_DEMO_ACTION_FAILEDの処理後に同じ提示へ回答するとRecordErrorになり業務とLLMを再実行しない
RecordError/業務・LLM不増
既存：backend/tests/unit/harness/test_task.py:282 test_承認の一回限りの実行_同じ提示へ同時回答すると片方を拒否して指定業務だけ実行する
gather/拒否1/業務1/Turn2
既存：backend/tests/unit/harness/test_task.py:300 test_質問の見出しの保存_生成されたtitleを指定すると保存値と同じ内容で提示する
提示/保存/TaskResult同title、直接登録とMetaあり
既存：backend/tests/unit/harness/test_task.py:334 test_Taskは承認後の生成失敗でも業務成功を保持する_LLMがRuntimeErrorを送出すると業務結果を保持してTurnと終了通知をfailedにする
業務1/結果Item存在/failed。本文完全一致は168/API398に依存
既存：backend/tests/unit/harness/test_task.py:352 test_Taskは承認後の生成失敗でも同じ業務を再実行しない_生成失敗後に同じ提示へ回答するとRecordErrorになり業務実行は1回でLLM呼び出しは2回のままになる
RecordError/再実行なし
既存：backend/tests/unit/harness/test_task.py:389 test_Taskは承認後の結果保存障害を伝播する_terminal_reply_resultの保存がOSErrorになると業務実行は1回で後続LLMとClient開始は増えない
OSError/後続生成・Client不増
既存：backend/tests/unit/harness/test_task.py:399 test_Taskは承認後の結果保存障害でも同じ業務を再実行しない_保存失敗後に同じ提示へ回答するとRecordErrorになり業務とLLMとClient開始は増えない
保存障害後の再回答拒否
既存：backend/tests/unit/harness/test_task.py:407 test_Taskは理由のない未承認回答を受付前に拒否する_approvedがFalseでreasonを省略するとValidationErrorになりTurnと業務実行とClient開始は増えない
ValidationError/受付前不変
既存：backend/tests/unit/harness/test_task.py:438 test_Taskは通知障害で完了済みTurnを変更しない_EventSinkがOSErrorを送出しても処理は正常終了してTurnはcompletedになる
通知障害と保存completed
既存：backend/tests/unit/harness/test_task.py:449 test_Taskは提示通知中のキャンセルでも完了済みTurnを変更しない_提示イベントでCancelledErrorが発生すると同じ例外型を伝播してTurnはcompletedを維持する
型/完了状態
既存：backend/tests/unit/harness/test_task.py:483 test_Taskが生成中だけClientを保持して正常終了時に閉じる_入力が開始で生成結果が回答なら開始1回と終了1回でRunner実行中だけ接続が開いている
生成中だけopen、直接登録あり
既存：backend/tests/unit/harness/test_task.py:512 test_Taskが回答ごとの生成に新しいClientを使う_初回入力の後に追加と回答すると異なるClientを各1回開いて各1回閉じる
異なる2Client各開閉
既存：backend/tests/unit/harness/test_task.py:528 test_Taskが生成失敗でもClientを閉じて失敗を記録する_RunnerがRuntimeErrorなら終了1回で元の例外を伝播しTurnはfailedになる
同一例外/close1/failed
既存：backend/tests/unit/harness/test_task.py:544 test_Taskが生成中のキャンセルでもClientを閉じる_Runner実行中にキャンセルすると終了1回でCancelledErrorを伝播しTurnはcancelledになる
cancel/close/cancelled
既存：backend/tests/unit/harness/test_task.py:570 test_Taskが時間上限到達でもClientを閉じる_Runnerが実行予算を超えると終了1回でTurnはfailedかつTIME_LIMIT_EXCEEDEDになる
seconds .05/TimeoutError/close、直接Metaあり
既存：backend/tests/unit/harness/test_task.py:606 test_TaskはTool開始時の回数上限を記録する_max_stepsが1なら業務実行0回でSTEP_LIMIT_EXCEEDEDになる
step1/業務0、direct Metaとbudget fixture
既存：backend/tests/unit/harness/test_task.py:622 test_Taskは次のLLM開始時の回数上限を記録する_max_stepsが2ならTool結果を保持してSTEP_LIMIT_EXCEEDEDになる
step2/Tool結果保持、同型の別条件
既存：backend/tests/unit/harness/test_task.py:639 test_TaskがClient開始失敗を実行失敗として記録する_Client開始時にConnectionErrorならRunner実行0回でTurnはfailedとなり元の例外を伝播する
同一ConnectionError/Runner0/failed
既存：backend/tests/unit/harness/test_task.py:656 test_Taskが入力受付拒否ではClientを開かない_初回入力済みSessionへ開始を再送するとRecordErrorでClient開始0回とRunner実行0回になる
受付拒否/Client・Runner0/不変、直接Metaあり
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:95 test_InmemoryAgentRecordRepositoryのsession_historyは完了履歴を状態変更せずページングする_完了Turnが1から3でlimitが2なら2と3を返しbefore_turn_numberが2なら1を返して実行状態はidleになる
completed_history、本文/ページ/不変
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:124 test_InmemoryAgentRecordRepositoryのsession_historyはページ外の実行中Turnも実行状態へ反映する_表示ページに含まれないTurn4がrunningなら履歴ページを変えず実行状態へTurn4を返す
completed_history、ページ外running/不変
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:151 test_InmemoryAgentRecordRepositoryのappendは保存原本と独立したItemを返す_返却本文を値から改ざんへ変更してもfindで取得した保存本文は値のままになる
appended_item、コピー独立
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:158 test_InmemoryAgentRecordRepositoryのappendは同じ保存キーの内容不一致を拒否する_customで保存済みの本文が値のとき別の値を追記するとRecordErrorになる
同fixture、RecordError
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:164 test_InmemoryAgentRecordRepositoryのappendは終了済みTurnへの追記を拒否する_Turnをfailedにした後にlateで追記するとRecordErrorになる
同fixture、終了後追記拒否
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:184 test_初回受付の定義照合_異なる定義名を指定すると記録を変更せず拒否する
直接owner/Meta準備、定義拒否は維持
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:197 test_初回受付の一回限りの実行_同じSessionへ同時入力すると片方だけTurnと入力を保存する
直接準備、メモリ競合。DBロック保証とは区別
既存：backend/tests/unit/harness/test_inmemory_agent_record_repository.py:219 test_Turn内のItem採番と保存時刻_turn_idが1のitem_numberは1と2でturn_idが2は1になりcreated_atは2026年11月2日0時と30秒後になる
直接準備、番号/保存日時
既存：backend/tests/integration/test_agent_record_repository.py:224 test_初回入力とTurnの同時保存_session_idが101でcontentが開始ならturn_numberは1でstatusはrunningになり入力本文は開始になる
META、Turn/入力/Session数
既存：backend/tests/integration/test_agent_record_repository.py:237 test_保存済み提示の取得_session_idが101でitem_idが401ならidが401でcontentが保存済み提示と等しいItemを返す
db/META、提示/コピー
既存：backend/tests/integration/test_agent_record_repository.py:248 test_回答と新Turnの同時保存_最新turn_numberが1でitemのidが401でreplyのapprovedがTrueならturn_numberが2で回答先が401の入力を保存する
META、新Turn/回答保存
既存：backend/tests/integration/test_agent_record_repository.py:262 test_表示用履歴のページング_turn_numberが1と2と3でlimitが2でbefore_turn_numberが3なら1と2のTurnと所属Itemだけを昇順で返す
db/_session/META、ページ/所属Item
既存：backend/tests/integration/test_agent_record_repository.py:281 test_実行状態のページ範囲からの独立_before_turn_numberが2でページ外のturn_idが203でstatusがrunningならexecutionのstatusはrunningでturn_idは203になる
META、ページ外execution
既存：backend/tests/integration/test_agent_record_repository.py:291 test_実行中Turnなしの状態_全Turnのstatusがcompletedならexecutionのstatusはidleでturn_idとstarted_atはNoneになる
META、idle
既存：backend/tests/integration/test_agent_record_repository.py:300 test_生成用履歴の全件取得_contextのsession_idが101で失敗Turnのerror_codeがEXECUTION_FAILEDなら今回入力を含む全Itemと同じ失敗コードを返す
db/_session/Meta、Session内全件/終了コード
既存：backend/tests/integration/test_agent_record_repository.py:316 test_Item追記の冪等性_keyがcustomでcontentのtextが値の追記を2回行うとItem件数は1で返却idは同じになる
CONTEXT、同key同内容1件
既存：backend/tests/integration/test_agent_record_repository.py:328 test_現在Turn内の保存キー検索_contextのturn_idが201でkeyがcustomなら保存済みItemを返しmissingならNoneを返す
CONTEXT、Turn限定検索
既存：backend/tests/integration/test_agent_record_repository.py:340 test_回答処理結果の保存_contentのresultのstatusがsucceededとfailedの各JSONを保存すると取得したcontentは保存前と等しくなる
METAからcontext、結果JSON/NULL LLM
既存：backend/tests/integration/test_agent_record_repository.py:357 test_提示とTurn完了の同時保存_llm_call_idが301でcontentのnameがchatなら提示のllm_call_idは301でTurnのstatusはcompletedになる
CONTEXT、提示/完了同時確定
既存：backend/tests/integration/test_agent_record_repository.py:372 test_LLM呼び出し開始の記録_record_keyが00000000000000000000000000000001なら同じUUIDとturn_idが201でsucceededがNoneの行を保存する
CONTEXT、開始UUID/NULL
既存：backend/tests/integration/test_agent_record_repository.py:384 test_LLM呼び出し終了の記録_call_idが301でdataのsucceededがTrueでinput_tokensが5でoutput_tokensが7なら各保存値が指定値と等しくなる
CONTEXT、保存usage/RequestID
既存：backend/tests/integration/test_agent_record_repository.py:397 test_Tool呼び出しと実行開始の同時保存_nameがlookupでcall_keyがcall1でargumentsのvalueが3でllm_call_idが301なら同じ内容のItemとrunningの実行行を保存する
CONTEXT、Tool開始同時保存
既存：backend/tests/integration/test_agent_record_repository.py:411 test_Tool結果と終了状態の同時保存_callのidが401でstatusがcompletedでpayloadのvalueが3ならrelated_tool_call_item_idが401の結果とcompletedの実行状態を保存する
CONTEXT、対応結果/終了保存
既存：backend/tests/integration/test_agent_record_repository.py:426 test_Firewall拒否の同時記録_statusがblockedなら実行状態はblockedで監査のevent_typeはunauthorized_tool_callになり結果Itemも1件保存する
CONTEXT、blocked/監査/結果
既存：backend/tests/integration/test_agent_record_repository.py:444 test_Turn失敗時の未終了処理の終了_statusがfailedでerrorがEXECUTION_FAILEDならTurnと実行中Toolはfailedになり未確定LLMはFalseで成功済みLLMはTrueを保持する
CONTEXT、関連終了/成功保持
既存：backend/tests/integration/test_agent_record_repository.py:465 test_終了済みTurnの変更防止_Turnのstatusがcompletedのときfailedを指定しても返却値はFalseでstatusはcompletedを保持する
CONTEXT、変更なし/False
既存：backend/tests/integration/test_agent_record_repository.py:504 test_初回受付の定義照合_session_idが101のagentがprototypeなのにagentにresearchを指定するとRecordErrorでTurn追加件数は0になる
META、定義拒否/記録0
既存：backend/tests/integration/test_agent_record_repository.py:511 test_初回メッセージの再送拒否_session_idが101にturn_numberが1を保存済みでstartへ101を再指定するとreasonはSESSION_ALREADY_STARTEDになる
META、再受付拒否
既存：backend/tests/integration/test_agent_record_repository.py:522 test_別会話の提示の取得拒否_item_idが401の所属session_idが102で取得対象のsession_idが101ならreasonはPRESENTATION_NOT_FOUNDになる
_session/META、対応拒否
既存：backend/tests/integration/test_agent_record_repository.py:535 test_古い提示への回答拒否_turn_numberが1の提示idが401で最新の2の提示idが402の状態で401へ回答するとreasonはPRESENTATION_CONFLICTになる
META、古い提示拒否
既存：backend/tests/integration/test_agent_record_repository.py:548 test_受付済み回答の再送拒否_user_messageにreply_to_item_idが401の回答を保存済みで401へ再回答するとreasonはPRESENTATION_CONFLICTになる
META、受付済み維持
既存：backend/tests/integration/test_agent_record_repository.py:561 test_処理中の会話への回答拒否_最新turn_numberが2でstatusがrunningの間に1の提示idが401へ回答するとreasonはTURN_IN_PROGRESSになる
META、running拒否
既存：backend/tests/integration/test_agent_record_repository.py:572 test_存在しない会話の取得拒否_保存済みsession_idが101だけで指定値が999ならreasonはSESSION_NOT_FOUNDになる
META、不存在拒否
既存：backend/tests/integration/test_agent_record_repository.py:583 test_存在しない提示の取得拒否_保存済み提示のitem_idが401だけで指定値が999ならreasonはPRESENTATION_NOT_FOUNDになる
META、提示不存在
既存：backend/tests/integration/test_agent_record_repository.py:594 test_ユーザー入力Itemの提示取得拒否_item_idが401のitem_typeがuser_messageで指定値が401ならreasonはINVALID_PRESENTATIONになる
META、Item種別拒否
既存：backend/tests/integration/test_agent_record_repository.py:607 test_次の提示を作れず実行失敗した会話への回答拒否_最新turn_numberが2でstatusがfailedでerror_codeがEXECUTION_FAILEDで提示がなく1の未回答提示401へ回答するとreasonはPRESENTATION_CONFLICTになる
META、最新失敗による拒否
既存：backend/tests/integration/test_agent_record_repository.py:622 test_終了済みTurnへのItem追記拒否_contextのturn_idが201で保存済みstatusがcompletedならRecordErrorでItem追加件数は0になる
CONTEXT、終了済み追記拒否
既存：backend/tests/integration/test_agent_record_repository.py:631 test_保存キーの内容不一致拒否_keyがcustomの保存済みcontentのtextが値なのに別の値を指定するとRecordErrorで保存済みtextは値を保持する
CONTEXT、同key別本文拒否
既存：backend/tests/integration/test_agent_record_repository.py:642 test_Itemの生成元LLM所属照合_contextのturn_idが201なのにllm_call_idが301の所属turn_idが202ならRecordErrorでItem追加件数は0になる
CONTEXT、LLM記録対応拒否
既存：backend/tests/integration/test_agent_record_repository.py:653 test_Tool結果の呼び出し所属照合_contextのturn_idが201なのにrelated_idが401の所属turn_idが202ならRecordErrorで結果Item追加件数は0になる
CONTEXT、Tool対応拒否
既存：backend/tests/integration/test_agent_record_repository.py:665 test_同一提示への回答受付の排他_itemのidが401でreplyのapprovedがTrueの回答を同時に2件送ると成功は1件でRecordErrorは1件になりTurnと入力は各1件だけ増える
META、専用DBの同時accept
既存：backend/tests/integration/test_agent_record_repository.py:679 test_同一Turn内のItem採番の排他_turn_idが201へkeyがaとbのItemを同時追記するとitem_numberは重複せず追記前の次番号から連番になる
CONTEXT、専用DBの採番競合
既存：backend/tests/integration/test_agent_record_repository.py:691 test_初回受付のロールバック_session_idが101へのcontent保存でDB例外を発生させるとTurn件数と入力件数は各0のままになる
META、部分保存失敗/別Tx読取。API移管判断はchat-atomic-startに従う
既存：backend/tests/integration/test_agent_record_repository.py:700 test_提示確定のロールバック_content保存でDB例外を発生させるとTurnのstatusはrunningでcompleted_atはNoneを保持し提示追加件数は0になる
CONTEXT、部分失敗/別Tx。API移管判断はchat-atomic-complete
既存：backend/tests/integration/test_agent_record_repository.py:714 test_追記結果のメタデータ返却_next_item_numberが5で保存時刻が2026年11月2日0時なら返却item_numberは5でcreated_atは保存行と等しくなる
CONTEXT、番号/日時返却
既存：backend/tests/integration/test_agent_record_repository.py:736 test_presentationは保存済みItemの番号と日時を返す_item_idが401でitem_numberが5でcreated_atが2026年11月2日0時なら120秒後でも同じ番号と日時を返す
db→stored_presentation_metadata:729/META、保存値保持
既存：backend/tests/integration/test_agent_record_repository.py:744 test_findは保存済みItemの番号と日時を返す_item_idが401でitem_numberが5でcreated_atが2026年11月2日0時なら120秒後のキー検索でも同じ番号と日時を返す
同fixture/CONTEXT、保存値保持
既存：backend/tests/integration/test_agent_record_repository.py:763 test_session_historyはItemの保存済み番号と日時を保持する_item_numberが1と2と5でcreated_atが2026年11月2日0時なら120秒後の表示履歴も同じ番号と日時を返す
db→stored_history_metadata:754/META、保存番号/日時
既存：backend/tests/integration/test_agent_record_repository.py:771 test_historyはItemの保存済み番号と日時を保持する_item_numberが1と2と5でcreated_atが2026年11月2日0時なら120秒後の生成履歴も同じ番号と日時を返す
同fixture/CONTEXT、保存番号/日時
既存：backend/tests/unit/harness/test_agent_tool.py:99 test_agent_toolは保存した結果JSONを即時返却と履歴復元で維持する_lookupのvalueが3なら業務を1回実行して保存値と両経路のSDK出力に同じJSONを使う
run_tool、保存/即時/履歴JSON完全一致
既存：backend/tests/unit/harness/test_agent_tool.py:130 test_agent_toolは保存済み結果の再利用で副作用を重複させない_lookupのvalueが3で同じ指示元LLMとcall_idを再送したら新しいRunStateでも同じJSONを返し業務実行は合計1回で記録と通知と予算消費は増えない
invocation/直接Meta135、業務/記録/通知/予算不増
既存：backend/tests/unit/harness/test_agent_tool.py:149 test_agent_toolは保存済み呼び出しのTool名不一致を拒否する_同じ指示元LLMとcall_idの保存Tool名がother_lookupで要求がlookupなら業務を実行せずRecordErrorになる
invocation、記録対応/業務0
既存：backend/tests/unit/harness/test_agent_tool.py:163 test_agent_toolは保存済み呼び出しの引数不一致を拒否する_同じ指示元LLMとcall_idのlookupの保存valueが3で要求valueが4なら業務を実行せずRecordErrorになる
invocation、引数対応/不変
既存：backend/tests/unit/harness/test_agent_tool.py:177 test_agent_toolは保存済み呼び出しの未確定結果を再実行しない_lookupのvalueが3の開始記録だけで結果記録がなければ業務を実行せずRecordErrorになる
invocation、未確定/業務0
既存：backend/tests/unit/harness/test_agent_tool.py:190 test_agent_toolはSDK入力不正を業務実行前に拒否する_lookupのvalueが文字列invalidなら業務実行とTool実行記録とTool通知は0件になる
run_tool、入力拒否/業務・記録・通知0
既存：backend/tests/unit/harness/test_agent_tool.py:204 test_agent_toolはFirewallの拒否を記録する_lookupのvalueが3でFirewallがFalseなら業務実行は0回でToolはblockedとなり監査のllm_call_idは1になる
run_tool、blocked/監査/業務0
既存：backend/tests/unit/harness/test_agent_tool.py:223 test_agent_toolは保存障害を入力不正に変換しない_start_toolがOSErrorを送出するとUserErrorのcauseに保持されTurnはfailedでLLM呼び出しは1回になる
直接登録234/Meta245、保存障害のcause/failed
旧予定：記載なし
変更：列挙77本の共通/直接owner・Meta準備のみ追随。名前で旧会社/owner条件を宣言するものの意味変更は専用判断待ち行へ分離
変更：既存RecordError等の条件/期待/ケースを維持。公開定義・例外表確定後の同型統合は今回編集予定から除外
変更：SQL691/700は原子性行にも参照される同じ既存テストであり二重新設/二重編集しない
編集先：backend/tests/unit/harness/test_task.py
編集先：backend/tests/unit/harness/test_inmemory_agent_record_repository.py
編集先：backend/tests/integration/test_agent_record_repository.py
編集先：backend/tests/unit/harness/test_agent_tool.py
未確定：公開例外型別/記録層公開境界・ロック順序の最終整理のみ未確定。今回準備変更の対象は全件特定済み

### chat-confirm-preview-existing Confirm preview/AskUser受付の準備追随
予定：変更 準備のみ
根拠：docs/specs/harness/terminal_tools/confirm/preview.md:109-116 認可後の回答照合
規則：既存条件維持、公開型別本数は未確定
単位：Backend：本数未確定
差分：変更対象15本を全列挙。他17本はDTO/構築型/Schemaだけで今回編集なし。7拒否は同じValueErrorの条件分割だが今回整理しない
条件：選択回答/質問回答
期待：提示/結果/受付抑止の既存保証
既存：backend/tests/unit/harness/test_confirm_preview.py:98 test_Confirmが保存済みpreviewを再取得せず提示時の入力と回答を業務へ渡す_queryが削除候補でselected_idsがbとaならpreview取得は1回で同じ入力と選択順を渡し成功結果をLLMへ引き継ぐ
setupと直接Meta100/102/113/120、成功結果の生成入力一致
既存：backend/tests/unit/harness/test_confirm_preview.py:155 test_Confirmは保存済み候補にない選択IDを受付前に拒否する_selected_idsがunknownならValueErrorになり訂正後に同じ提示へ回答できる
helper134の準備、記録/通知不変、訂正後受付
既存：backend/tests/unit/harness/test_confirm_preview.py:159 test_Confirmは選択IDの重複を受付前に拒否する_selected_idsがaとaならValueErrorになり訂正後に同じ提示へ回答できる
同helper、重複拒否
既存：backend/tests/unit/harness/test_confirm_preview.py:163 test_Confirmは最小選択数未満の回答を受付前に拒否する_最小1件の提示へselected_idsを空で送るとValueErrorになり訂正後に同じ提示へ回答できる
同helper、最小違反
既存：backend/tests/unit/harness/test_confirm_preview.py:167 test_Confirmは最大選択数を超える回答を受付前に拒否する_最大1件の提示へaとbを選ぶとValueErrorになり訂正後に同じ提示へ回答できる
同helper、最大違反
既存：backend/tests/unit/harness/test_confirm_preview.py:171 test_Confirmは文字列以外の選択IDを受付前に拒否する_selected_idsに整数123を指定するとValueErrorになり訂正後に同じ提示へ回答できる
同helper、型違反
既存：backend/tests/unit/harness/test_confirm_preview.py:175 test_Confirmは選択回答による成果物の差し替えを受付前に拒否する_selected_idsがaの回答にartifactを含めるとValueErrorになり訂正後に同じ提示へ回答できる
同helper、artifact差替え拒否
既存：backend/tests/unit/harness/test_confirm_preview.py:179 test_Confirmは選択UIへの承認形式の回答を受付前に拒否する_selected_idsの代わりにapprovedがTrueの回答を送るとValueErrorになり訂正後に同じ提示へ回答できる
同helper、別回答型拒否
既存：backend/tests/unit/harness/test_confirm_preview.py:183 test_Confirmは0件選択を許す提示の空回答を業務へ渡す_min_selectedとmax_selectedが0でselected_idsが空なら業務を1回実行して空配列を渡す
setup/直接Meta190/194、calls1/空結果
既存：backend/tests/unit/harness/test_confirm_preview.py:218 test_Confirmの選択回答は同時送信されても1回だけ受け付ける_同じ提示へselected_idsがaの回答を2件同時送信すると片方がRecordErrorになり業務とpreview取得は各1回になる
failure fixture/直接Meta222/223、RecordError1/業務1
既存：backend/tests/unit/harness/test_confirm_preview.py:231 test_Confirmの選択処理は後続生成が失敗しても再実行しない_selected_idsがaの業務成功後に生成が失敗すると業務とpreview取得は各1回でTurnはfailedになる
failure fixture/直接Meta235/236、failed/業務1
既存：backend/tests/unit/harness/test_confirm_preview.py:244 test_Confirmは選択処理後の生成失敗でも回答済み提示への再回答を拒否する_失敗後に同じ提示へselected_idsがaの回答を送るとRecordErrorになり業務実行は1回のままになる
failure execution/直接Meta247、再実行なし
既存：backend/tests/unit/harness/test_confirm_preview.py:290 test_Confirmはpreview取得失敗で提示を確定しない_previewが取得失敗のRuntimeErrorを送出すると業務実行は0回でterminal_resultは保存されずTurnはfailedになる
直接登録302/Meta312、例外/提示0/業務0
既存：backend/tests/unit/harness/test_confirm_preview.py:426 test_Confirmのhandle_replyは提示外の選択IDを拒否する_selected_idsがunknownなら提示されていないを含むValueErrorとなり業務を実行しない
直接Meta438、ValueError/業務0
既存：backend/tests/unit/harness/test_confirm_preview.py:445 test_Taskは質問数と回答数の不一致を受付前に拒否する_質問が2件で回答が1件なら件数を含むValueErrorとなり記録は変わらず2件の回答へ訂正すると受付できる
直接登録447/Meta467/474/477、拒否不変と訂正後受付
旧予定：記載なし
変更：列挙15本の共通/直接Metaとowner登録を追随し全期待/ケース維持。新規仕様・例外型追加なし
編集先：backend/tests/unit/harness/test_confirm_preview.py
未確定：具象型別の最終本数整理のみ公開定義確認待ち

### chat-runner-recorder-existing AgentRunner/LLM記録の準備追随
予定：変更 準備のみ
根拠：docs/specs/features/chat/modules/LLM_CALL_RECORDER.md:23 記録対応
規則：責務説明変更で専用本数を補作しない
単位：Backend：本数未確定
差分：4本の直接準備のみ変更。形式修正/記録の新規条件なし
条件：形式修正/障害/記録
期待：既存生成/保存期待維持
既存：backend/tests/unit/harness/test_agent_runner.py:26 test_AgentRunnerは不正な最終出力を修正して採用したLLMを記録する_wrongがTrueのJSONの後にChat本文が修正できましたならLLM呼び出しは2回で最終出力のllm_call_idは2になる
直接登録28/Meta31、LLM2/採用ID2
既存：backend/tests/unit/harness/test_agent_runner.py:42 test_最終出力の形式修正は最大2回で終了する_badを3回返すとModelBehaviorErrorになりLLM呼び出しは3回でTurnはfailedになる
直接登録44/Meta53、LLM3/failed
既存：backend/tests/unit/harness/test_agent_runner.py:63 test_通信失敗では再試行しない_OSErrorのnetworkを返すと同じ例外型を送出しLLM呼び出しは1回でTurnはfailedになる
直接登録65/Meta74、型/LLM1/failed。同一例外オブジェクトの検証ではない
既存：backend/tests/unit/harness/test_agent_runner.py:84 test_AgentRunnerは実ChatCompletionsアダプタのRequestIDとusageを記録する_応答のprompt_tokensが5でcompletion_tokensが7ならHTTP呼び出しは1回で両値とRequestIDを保存する
直接登録112/Meta123、MockTransport HTTP1/ID/usage5・7
旧予定：記載なし
変更：列挙4本の直接owner登録/TaskRunMetaのみ追随。透過的start_task/Model helperに編集予定なし
編集先：backend/tests/unit/harness/test_agent_runner.py


### chat-lock-order-contract Session→Turnロック順序の単体根拠
予定：判断待ち
根拠：docs/specs/features/chat/API.md:28,483 Session/Turnロック
規則：Backend §14.2:648とDB_LOCK_ORDER:3-9。順序未定義時は合意を先に確認
単位：Backend：本数未確定
差分：APIにはSession→Turn順序があるがDB_LOCK_ORDERの表にはusers→invitationsしかない。既存並行DBテストは取得順序単体の代用不可
条件：記録整合性へ責務変更する保存処理
期待：Session→Turn、外部I/O中ロック保持なし
旧予定：記載なし
変更：DB_LOCK_ORDERに必要な順序の記載・合意を確認後、公開正常と兼用する単体の観測範囲を決める。SQL文字列/ORM呼び方固定を避ける
編集先：backend/tests/unit/repositories/test_agent_record_repository.py
未確定：APIとDBロック順序規約の対象表の対応、既存単体の保証範囲を確認待ち

## 施策
15280ddの実装・既存テストを、eda9f0bの7951d83以降の作成者UserID化、本人meta化、有効Roleによる会社・操作権限確認と照合する。API・業務Service・Repository・通常Tool・TerminalTool・画面を業務一体で評価。旧planに施策独立groupは存在しない。旧v0.1は参照していない。
集計：Backend確定分2本、画面確定分0ケース。未確定：Backend=true、画面=true。
- Red編集予定：backend/tests/integration/api/campaigns/test_edit_campaign.py (既存)
- Red編集予定：backend/tests/integration/api/campaigns/test_get_campaign.py (既存)
- Red編集予定：backend/tests/integration/api/campaigns/test_list_campaigns.py (既存)
- Red編集予定：backend/tests/support/db.py (既存)
### campaign-api-list-existing GET /api/v1/campaigns：既存一覧・検索・ページング
予定：変更 準備のみ
根拠：docs/specs/INTERNAL_API_INDEX.md:14-37 API一覧には施策GET/PUTの定義なし
規則：Backend §14.2 629-635：API正常ケース行・エラー行・原子性図から導出。現行の施策API個別設計なし
単位：Backend：本数未確定
差分：旧planはこの業務全体を欠落。既存9メソッド中の未認証1本は同じ施策バッチの401応答行に表示し、ここは8メソッド13実行ケース。現行設計にAPI正常ケース表/エラー表が存在せず必要本数・過剰分割を確定できない。予定する編集は作成者fixtureとその呼出し準備だけ。
条件：既存の会社別一覧、archived3状態×通常/意味検索、limit2の続き、意味検索、期間条件
期待：今回変更のない一覧・検索・期間契約を維持。会社・認可は有効Roleに基づく
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:20 test_一覧_作成順の降順で返し他社の施策を含めない
他社会社をnew_accountで作り、自社2件だけを日時降順で取得。0投稿の空集計を確認。同社別作成者は未準備
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:45 test_一覧_archivedの3状態が通常一覧と意味検索で同じように動く
36-44のparametrizeで6実行ケース。自社の未archive/archiveを準備し、タイトル集合・archive時刻・similarity有無を確認。明示idなし
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:71 test_一覧のページング_limitで区切りnext_cursorで続きを取得できる
同時刻3件をlimit2で2回取得しID降順と次cursorなしを確認
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:84 test_カーソル不正_壊れたcursorのとき400_INVALID_ARGUMENT
cursor=brokenで400/codeを確認
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:91 test_意味検索_queryがあるとき類似度の高い順でsimilarityを返す
5項目検索文とFakeEmbeddingに対応する2施策。先頭ID・similarity>0.99・降順を確認
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:117 test_意味検索_タイトルだけの検索で対象施策を取得できる
markerの有無で直交vectorを返すFakeへ差替え、タイトルのみqueryで対象IDを確認。exactな意味検索モデルを証明するテストではない
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:138 test_日付範囲の指定不正_タイムゾーンがないとき400
TZなしcreated_fromで400/INVALID_ARGUMENTを確認
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:151 test_一覧の期間指定_created_toより前の施策だけを返す
固定時計の前後2件を準備しtoだけで古いID、fromだけで新タイトルを確認。名前はtoのみだが本体はfromも検証
旧予定：記載なし
変更：backend/tests/support/db.py の insert_campaign（105-142）をUser作成者へ対応させる共有準備変更を予定
変更：backend/tests/integration/api/campaigns/test_list_campaigns.py の insert_campaign呼出しにaccount/other.user_idを渡す。既存の順序・検索・archive・期間アサーションとケース集合を維持
編集先：backend/tests/integration/api/campaigns/test_list_campaigns.py
編集先：backend/tests/support/db.py
未確定：準備のみの変更予定は明示。archived6ケースの必要性、同社別人条件、有効Role接続、追加本数・具体名・製品編集判断はAPI正常/エラー行の確定待ち

### campaign-api-detail-existing GET /api/v1/campaigns/{campaign_id}：既存詳細
予定：変更 準備のみ
根拠：docs/specs/harness/tools/get_campaign/tool.md:44-85 会社単位参照・archive参照は通常Toolの契約。HTTPケース表の代用対象外
規則：Backend §14.2：HTTP APIの本数はAPI個別設計から求める
単位：Backend：本数未確定
差分：4メソッド4ケースは既存。他社と不存在は同codeだがAPIのエラー行が存在しないため統合を断定できない。本人限定でないという通常Tool仕様はあるがAPI正常本数への転用は不可。
条件：他社ID・archive済み実在ID・不存在ID・0
期待：既存HTTP契約を維持し、User作成者に移行。会社共有参照の正本を確認
既存：backend/tests/integration/api/campaigns/test_get_campaign.py:13 test_認証済みContext_他社の施策IDを指定しても404
別会社の施策を作り404/CAMPAIGN_NOT_FOUNDを確認
既存：backend/tests/integration/api/campaigns/test_get_campaign.py:23 test_詳細_Archive後も投稿と記憶と集計を返す
施策・公開成功投稿・完了計測・記憶を直接投入しarchive。200、施策ID/日時、投稿ID/状態、landing_rate=.25、completed_count=1、記憶、has_more_posts=falseを確認
既存：backend/tests/integration/api/campaigns/test_get_campaign.py:45 test_詳細_存在しないidのとき404_CAMPAIGN_NOT_FOUND
999999999で404/codeを確認
既存：backend/tests/integration/api/campaigns/test_get_campaign.py:52 test_詳細_idが0のとき400
path0で400を確認
旧予定：記載なし
変更：backend/tests/support/db.py の insert_campaign（105-142）と insert_post（145-198）をUser作成者・Session所有者・要求者へ対応させる共有準備変更を予定
変更：backend/tests/integration/api/campaigns/test_get_campaign.py の insert_campaign/insert_post呼出しへaccount/other.user_idを渡す。既存archive・投稿・記憶・集計およびエラー期待を維持
編集先：backend/tests/integration/api/campaigns/test_get_campaign.py
編集先：backend/tests/support/db.py
未確定：準備のみの変更予定は明示。API設計欠落により本数・同社別作成者条件の採用・製品編集判断は保留。通常Tool設計からHTTPテストを追加しない

### campaign-api-edit-existing PUT /api/v1/campaigns/{campaign_id}：既存直接編集
予定：変更 準備のみ
根拠：docs/specs/harness/terminal_tools/confirm/campaign.md:16-22 既存編集APIの扱いは新規Confirmと区別
規則：Backend §14.2：API正常/エラー/原子性はAPI正本から導出
単位：Backend：本数未確定
差分：既存8メソッド中CSRF1本は同じ施策バッチの403応答行に表示。ここは7メソッド7ケース。公開API正本・エラー表・原子性図がなく必要数や追加本数は未確定。予定する編集はUser作成者fixtureと呼出し準備だけ。新規Confirmは通常編集の代替ではない。
条件：一致時刻・同内容・古い時刻・archive・他社・時刻欠落・業務条件不備
期待：既存直接編集の契約を維持し、作成者準備をUser化。Confirm新規作成の代用対象から除外
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:20 test_編集_expected_updated_atが一致するとき200で更新されEmbeddingが更新される
一致時刻とtitle編集後。HTTP200/ID/title/旧Turn属性なし、Embedding呼出し1、別Sessionでタイトル・hash・vector確認。障害注入なしで原子性失敗テストではない
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:43 test_編集_検索対象の5項目が同じなら再Embeddingしない
同一5項目と一致時刻で200、Embedding呼出し0
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:54 test_編集の競合_古いexpected_updated_atのとき409_CAMPAIGN_CONFLICT
2000年の時刻で409/code/agent_turn_id=null
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:65 test_編集_Archive済みCampaignはEmbeddingを生成せず409_CAMPAIGN_ARCHIVED
archive後の更新を409/code/retryable=false/Turnなし/Embeddingなし/別Sessionで元title維持と確認
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:81 test_編集_他社の施策のとき404
別会社の施策を2030年期待時刻で更新し404のみ確認。codeとDB不変は未assert
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:91 test_編集_expected_updated_atがないとき400
期待時刻を省略して400/INVALID_ARGUMENT/field_errorsのfield確認
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:101 test_編集_業務条件違反のとき422_INVALID_CAMPAIGN
title=a改行bで422/code/title field確認。新Confirm設計79は暫定業務条件の昇格を禁止
旧予定：記載なし
変更：backend/tests/support/db.py の insert_campaign（105-142）をUser作成者へ対応させる共有準備変更を予定
変更：backend/tests/integration/api/campaigns/test_edit_campaign.py の insert_campaign呼出しへaccount/other.user_idを渡し、既存編集・競合・archive・入力期待とケース集合を維持
編集先：backend/tests/integration/api/campaigns/test_edit_campaign.py
編集先：backend/tests/support/db.py
未確定：準備のみの変更予定は明示。有効Role会社境界の接続・製品編集判断・原子性の追加本数はAPI正本と変更範囲の合意待ち

### campaign-api-list-unauthenticated GET /api/v1/campaigns：既存Cookie欠落401応答
予定：維持
根拠：docs/specs/INTERNAL_API_INDEX.md:39-49 共通認証の責務。施策個別APIのエラー表は欠落
規則：今回のユーザー追補：APIごとの401/403は各業務が所有。共通gate単体だけログイン依存。必要本数はAPI正本待ち
単位：Backend：本数未確定
差分：実在する施策API応答テスト1本として施策側が所有。共通認証単体へ移管しない。既存の入力・期待・準備に編集予定なし。API正本欠落のため必要本数は未確定
条件：Cookieなしで施策一覧GET
期待：既存HTTP401期待を施策業務内で維持
既存：backend/tests/integration/api/campaigns/test_list_campaigns.py:145 test_未認証_Cookieがないとき401
anonymous clientで一覧取得し401。施策の行データを作る準備なし
旧予定：記載なし
未確定：既存1本の維持は確定。正常/エラー表欠落によるAPI全体の必要本数は確認待ち

### campaign-api-edit-csrf PUT /api/v1/campaigns/{campaign_id}：既存CSRF欠落403応答
予定：変更 準備のみ
根拠：docs/specs/INTERNAL_API_INDEX.md:39-49 共通認証の責務。施策個別APIのエラー表は欠落
規則：今回のユーザー追補：APIごとの401/403は各業務が所有。共通gate単体だけログイン依存。必要本数はAPI正本待ち
単位：Backend：本数未確定
差分：実在する施策API応答テスト1本として施策側が所有。403の期待と欠落header入力を維持し、旧marketer作成者の行準備だけ変更予定。共有gate単体を追加しない
条件：既存施策を準備し、X-CSRF-Tokenを除去してPUT
期待：既存HTTP403期待を施策業務内で維持
既存：backend/tests/integration/api/campaigns/test_edit_campaign.py:112 test_編集_CSRFトークンがないとき403
account headersからX-CSRF-Tokenを除去してPUTし403
旧予定：記載なし
変更：backend/tests/support/db.py の insert_campaign（105-142）をUser作成者へ対応させる共有準備変更を利用
変更：backend/tests/integration/api/campaigns/test_edit_campaign.py:113 の insert_campaign作成者引数をaccount.user_idへ対応し、header除去とHTTP403アサーションを維持
編集先：backend/tests/integration/api/campaigns/test_edit_campaign.py
編集先：backend/tests/support/db.py
未確定：準備のみの変更予定は明示。施策APIエラー表欠落のため必要本数・新規応答ケースは確認待ち

### campaign-service-contract CampaignService.list/detail/edit・新規作成業務Service
予定：判断待ち
根拠：docs/specs/harness/terminal_tools/confirm/campaign.md:234-245 有効な所属・操作権限、User作成者、Embeddingと新規保存の責務
規則：Backend §14.2 643-646：公開method定義の正常1、例外表の物理型ごと1
単位：Backend：本数未確定
差分：旧planに施策Serviceの独立行なし。CLASS_INDEX:3-9にCampaignService/Writerなし。実装list:65/detail:135/edit:160、ApprovalService.upsert:53は実在するが、対応する現行クラス設計公開method・例外表は未発見。APIやDBMLの説明から単体本数を作れない。
条件：実行者UserIDをmetaから、会社・権限を業務Serviceの要求単位依存から取得
条件：既存CampaignServiceはAuthContext.company_idとmarketer_idに依存。新CampaignWriterは概念名
期待：作成者をRole IDとして保存しない。有効Roleによる所属・操作権限確認。新規保存とEmbeddingは同じ業務Tx
旧予定：記載なし
変更：公開methodの正本と新規作成の接続先を確認してから正常・物理例外型の行を導出する
変更：承認済み案のUserID/Role会社境界を公開正常ケースの準備・期待へ組み込む予定。現時点では具体テスト名と例外型を創作しない
未確定：クラス設計の公開method定義・例外表が欠落。旧upsertを新規作成関数の完成契約とみなせない。対象公開境界が未確定のため予定テストfileも未選定でplannedTestFiles=[]

### campaign-repository-contract CampaignRepository.get/references/insert/update_if_unchanged/upsert_embedding/list_by_created/search
予定：判断待ち
根拠：docs/specs/harness/tools/get_campaign/tool.md:77-85 会社条件付きRepository.getと公開済み投稿集計の再利用
規則：Backend §14.2 643-646：公開method定義と例外表から導く。DBML列だけで保存・制約テスト増設は禁止
単位：Backend：本数未確定
差分：Repository実装:33/40/45/50/67/99/114/142/171は実在するがクラス設計・例外表なし。施策API結合で間接的に検証されることと、規約のRepository単体が存在することは別。DBML:223-241のUser列だけから独立保存テストを追加しない。旧storage除外17-20は他バッチと共有の除外記録であり施策固有の新規行には再分類しない。
条件：同じ会社を参照。作成者本人だけに限定しない
条件：insert(company_id, marketer_id, ...)が旧created_by_marketer_idを設定している
期待：現在のモデルcreated_by_user_idとの整合。会社境界の保存/読取は公開業務契約内で確認
旧予定：記載なし
変更：insertのUser作成者受渡しをどの公開正常methodで確認するかクラス設計確定後に決める
変更：get/references等の会社境界は既存業務契約の維持として扱い、SQL文字列・ORM呼び方固定やDB制約専用テストを追加しない
未確定：Repositoryの現行公開method設計・物理例外型が未定義。追加対象を導けないため予定テストfileも未選定でplannedTestFiles=[]

### campaign-get-tool 通常Tool get_campaign・読取業務Service
予定：判断待ち
根拠：docs/specs/harness/tools/get_campaign/tool.md:5-24,44-85,123-131 関数定義・会社単位参照・集計・失敗の扱い
規則：Backend §14.2：公開正常関数定義あり。失敗状況表はあるが物理例外型表ではない
単位：Backend：1本
差分：公開正常の1単位は導けるが、定義は概念Reader境界を含む。接続済みとするbusiness.py/harness_business.pyは両worktreeで未発見。施策専用unit tool testsも未発見。123-131の表はcode相当を示すだけで、同一AppErrorを別本数へ分割する根拠ではない。
条件：campaign_idだけを公開入力、実行者はUser meta、会社・認可は要求単位依存
条件：同社の別作成者とarchive済みも参照。公開済み投稿だけ集計。0投稿は正常空集計
期待：保存済み5項目・UTC日時・archive・summary・similarity=None。取得のための外部通信・書込なし
期待：不存在/他社はCAMPAIGN_NOT_FOUND相当、取得集計失敗はCAMPAIGN_GET_FAILED相当。空成功へ変換しない
旧予定：記載なし
変更：実在する接続先・公開関数へのテスト境界を確認し、1正常method内でUser metaと認可Role会社を使う取得・集計結果を確認する案を確定する
変更：公開正常の具体的fixture（同社別作成者、archive、0投稿等）の組合せと物理例外型を確認してから具体名・ケースを決める。codeごとの例外methodを独断で増設しない
未確定：設計と固定HEADの接続状態に不一致。具体条件・例外型の正本確認待ち。実在する接続先・補完範囲が未合意のため予定テストfileは未選定でplannedTestFiles=[]

### campaign-search-tool 通常Tool search_campaigns・検索業務Service
予定：判断待ち
根拠：docs/specs/harness/tools/search_campaigns/tool.md:5-28,71-87 会社共有検索・公開関数・集計の再利用
規則：Backend §14.2：公開関数の正常1。失敗codeで単体例外methodを増やさない
単位：Backend：1本
差分：施策の業務内で検索も対応。旧planなし。rootに業務Toolの接続コード/専用unit tool testsなし。既存HTTP意味検索は通常Tool公開関数の代替ではない。
条件：同じ会社の施策、作成者本人に限定しない。User metaと要求単位の会社・認可依存
期待：意味検索の順序・0件・集計契約を維持し会社を分離
旧予定：記載なし
変更：get_campaignと共通の業務DTO・要求単位依存の接続先を確定し、正常1methodの具体条件を決める
変更：既存API検索のパラメータ件数をTool単体へ複製しない。例外表の物理型を確認してから例外本数を導出する
未確定：実接続と公開例外型、正常条件の組合せ確定待ち。実在する接続先・補完範囲が未合意のため予定テストfileは未選定でplannedTestFiles=[]

### campaign-confirm-create TerminalTool Confirm(create_campaign)・新規作成業務関数
予定：判断待ち
根拠：docs/specs/harness/terminal_tools/confirm/campaign.md:22-51,79-95,172-189,234-245 個別設計案・User作成者・Role会社・新規Tx
規則：Backend §14.2：汎用Confirm公開正常と個別業務Serviceを区別。API図ではないためAPI原子性本数へ転用しない
単位：Backend：本数未確定
差分：新規接続は個別設計案と明示され、CampaignWriterは概念名。既存CampaignApprovalServiceは更新分岐/旧受付/旧履歴を含む。汎用Confirm単体は実在するが、施策作成者・認可・保存を検証していない。物理例外表/個別業務公開method定義がないので追加総数未確定。
条件：提示時は業務保存なし。承認時は保存済み5項目とUser metaを業務関数へ渡す
条件：未承認は業務実行なし。作成者UserID、会社は業務Service依存。有効Roleで所属・権限確認
条件：新規だけ。旧upsert・専用Turn/履歴受付は呼ばない
期待：施策とEmbeddingを同じ業務Txで新規保存。確定後にid/title/created_atを返す
期待：確定業務失敗だけBusinessFailureへ。成否不明は伝播。既存施策の上書きなし
旧予定：記載なし
変更：汎用Confirmの提示/承認/未承認テストはチャット担当で維持し、施策固有保存との対応を設計確定後に作る
変更：業務公開正常ケースにUser作成者・有効Role会社・新規専用・Embedding同一Txを含める予定。旧API失敗注入や実DB保存テストを根拠なく流用しない
未確定：業務Service公開method・物理例外型・操作記録対応・UI同期が未確定。原子性方針はあるが規約上の追加テスト境界を確定できない。予定テストfileも未選定でplannedTestFiles=[]

### campaign-ui 施策一覧・詳細・編集・新規Confirm画面
予定：判断待ち
根拠：docs/specs/SCREEN_INDEX.md:16-17 施策一覧・詳細の画面全体
規則：Frontend §21.2 1503-1510：提供操作/エラー表示の明示行につき1ケース
単位：画面：未確定
差分：features/campaignsの画面設計は現行docsに存在しない。SCREEN_INDEXとUSECASE:36-38のAgent経由追加予定は操作行ではない。Frontend施策専用結合テスト未発見。旧planの投稿画面『施策候補/選択/未選択』requirements3件は投稿の利用側契約であり施策に重複計数しない。
条件：画面一覧には一覧・詳細があり、frontend/features/campaigns/apiに一覧・詳細・編集の通信が実在
期待：本人UserIDとRole会社を画面の通信・結果へ反映する対象を操作/エラー行で確定
旧予定：記載なし
変更：施策画面の提供操作/エラー表示の正本とAPI有無を確認してから行別1ケースを導出する
変更：新規ConfirmのUI接続はcampaign.md:247-252の判断後に具体化する。画面一覧から操作・エラーを創作しない
未確定：画面操作/エラー行欠落。USECASEに施策作成のAgent業務ケースは未定義。対象画面の補完範囲が未合意のため予定テストfileも未選定でplannedTestFiles=[]

### campaign-domain-existing 施策検索テキスト・hash・業務条件の既存単体
予定：維持
根拠：docs/specs/harness/terminal_tools/confirm/campaign.md:77-81,240-245 既存業務検証・検索テキスト再利用。暫定条件の昇格を禁止
規則：Backend §14.2：今回変更のない既存契約は維持。公開設計のない個別補助テストを増設しない
単位：Backend：本数未確定
差分：既存3メソッド3ケースは今回の本人ID変更を含まない。179の名前と入力部位にずれ、各名の公開関数識別/具体値も不足。今回の新規単体本数の根拠にしない。
条件：5項目検索文の固定順/空白正規化、title変更hash、title改行と本文制御文字
期待：既存検証を維持するが新たな合意済み入力条件として転記しない
既存：backend/tests/unit/test_domain.py:156 test_検索テキスト_施策の5項目を固定順で含め空白を正規化する
CampaignContentの全角/連続空白から5項目検索文の完全一致
既存：backend/tests/unit/test_domain.py:163 test_検索テキスト_タイトルだけが変わると内容ハッシュも変わる
title変更前/変更後で検索文hash不一致
既存：backend/tests/unit/test_domain.py:179 test_施策の業務条件_タイトルの改行と制御文字を拒否し本文の改行は許可する
本文改行はerrors=[]、title改行はfield=title、本文NULはfield=target_profile。名前の『タイトルの改行と制御文字』に対し制御文字の実入力は本文側
旧予定：記載なし


## 投稿
公開成功済み投稿の通常一覧・意味検索・ライブ値境界ページング、PostService.list、PostRepository.list_posts、共通値cursorの一次所有、投稿画面の全明示操作/エラー。公開保存・作成者user参照と詳細の設計不足を判断待ちとして含む。
集計：Backend確定分18本、画面確定分25ケース。未確定：Backend=true、画面=false。
- Red編集予定：backend/tests/integration/api/metrics/test_get_metrics.py (既存)
- Red編集予定：backend/tests/integration/api/posts/test_get_post.py (既存)
- Red編集予定：backend/tests/integration/api/posts/test_list_posts.py (既存)
- Red編集予定：backend/tests/support/db.py (既存)
- Red編集予定：backend/tests/unit/repositories/test_post_repository.py (新規)
- Red編集予定：backend/tests/unit/services/test_list_cursor.py (新規)
- Red編集予定：backend/tests/unit/services/test_post_service.py (新規)
- Red編集予定：frontend/features/posts/tests/postList.integration.test.tsx (新規)
### posts-api-first GET /api/v1/posts：公開済み投稿の閲覧
予定：統合
根拠：docs/specs/features/posts/API.md:19,28–31,109–127,148–163 公開済み投稿の閲覧
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：取得結果の多くは一致。旧テストは正常1行を6メソッドへ分割し、両社不一致/同社別作成者・同値境界・下限以上上限未満を十分検証しない。旧案9paramsは候補で必要ケース数ではない。
条件：自社Postと所属Campaignの両方の会社が一致、publish_x_post/succeeded。作成者限定なし、archive含む
条件：施策/UTC半開期間/日時又はPVのasc/desc/limit、pending・failedは末尾
期待：200、指定上限/順序/表示値、後続時は返却末尾の値cursor、空も正常、書込なし
既存：backend/tests/integration/api/posts/test_list_posts.py:36 test_一覧_公開日時の降順が既定で他社の投稿を含めない
他社1件と自社2件から自社降順、施策情報・pending・similarityを確認
既存：backend/tests/integration/api/posts/test_list_posts.py:131 test_PV順_completedだけを値ありとしfailed部分値とpendingを末尾に置く
asc/descの2params。completed順、failed部分値/measured_atがnull
既存：backend/tests/integration/api/posts/test_list_posts.py:281 test_施策での絞り込み_campaign_idを指定したとき該当施策の投稿だけを返す
同社2施策のうちAのみ返却
既存：backend/tests/integration/api/posts/test_list_posts.py:311 test_公開範囲の指定_published_toより後の投稿を含めない
上限より古い/新しい投稿を置くが上限ちょうどは置かない
既存：backend/tests/integration/api/posts/test_list_posts.py:324 test_未公開の投稿の一覧_公開状態がfailedなら一覧は空になる
RequestをFAILEDへ更新して空一覧
既存：backend/tests/integration/api/posts/test_list_posts.py:338 test_Archive後の投稿一覧_施策がArchive済みでも投稿1件とArchive日時を返す
archive後の投稿と日時保持
旧予定：#47
変更：正常閲覧1メソッドの同観点入力差へ既存条件を移し、HTTP200/共通形式/各表示値を保持する。
変更：Postのみ自社/Campaignのみ自社の交差不一致、他社、公開失敗/別operation除外と、同社別作成者/アーカイブ包含を正常データに組み込む。作成者はuser_id、Role IDとは別値を用意する。
変更：同日時のID順、PV同値のID順、未計測群内順、期間端の含有/除外とlimit+1判定を同じ公開正常契約で確認する。
変更：旧案の具体9paramsを承認済み必要数とは扱わず、入力/期待を確定してからRed一覧を提示する。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-api-continue GET /api/v1/posts：続きの閲覧
予定：変更
根拠：docs/specs/features/posts/API.md:20,31,113–127 続きの閲覧
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：SnapshotItem保存件数と固定projectionの期待が新契約と逆。変化しないデータでの順序期待は引継げる。旧案9paramsは必要本数に固定しない。
条件：同じ正規化条件と前回の値境界。sort/order省略復元、limit可変
条件：境界元行の削除/更新、ページ間計測/施策情報更新、同社別利用者、時間経過
期待：境界後の最新行又は正常空。元行再取得不要。本人束縛/TTLなし。重複なし全件保証は要求対象外
既存：backend/tests/integration/api/posts/test_list_posts.py:55 test_一覧のページング_公開日時のkeysetで重複なく取得できる
3投稿を2+1件で取得、SnapshotItem保存3件もassert
既存：backend/tests/integration/api/posts/test_list_posts.py:72 test_PV順の並び替え_未計測をnullsLastにしkeysetで続きを取得できる
完了2件の次にpending。値境界そのものは検証していない
既存：backend/tests/integration/api/posts/test_list_posts.py:87 test_Snapshot_Page間で元データの追加除外順序と表示値が変わっても固定される
追加/PV/施策名/archive/公開失敗変更後も古い3行/値を要求
旧予定：#48 / #r10
変更：55行のSnapshotItem count/read_snapshot_cursorを除去し、72行と87行のデータ準備を同じ続き正常メソッドへ統合する。
変更：87行の古いmiddle/lowが必ず返る期待と旧施策名/PV期待を削除し、署名済みの過去値境界より後に現在も該当する行だけを期待する。更新で空になる場合も200/空/next=nullを検証する。
変更：境界元不在、完了値から未完了への境界、未完了境界の日時/ID、sort/order復元、limit変更、同社別userと30分経過の利用を条件候補へ対応する。
変更：Snapshotテスト名と全件重複なしの無条件宣言をライブ契約に合わせる。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-api-search GET /api/v1/posts：投稿の意味検索
予定：変更
根拠：docs/specs/features/posts/API.md:21,109,120,123,156,163 投稿の意味検索
規則：Backend §14.2：関連ユースケース行ごと1本
単位：Backend：1本
差分：意味検索本体の正常契約は一致。削除モデルへのcount参照は収集/準備不備。API根拠は存在するがRepository.search_postsの独立クラス正常/例外導出は別途保留。
条件：正規化query、必要な施策/公開期間/limit、通常ページング引数との排他
期待：類似度降順/同値ID降順、数値similarity、next_cursor=null、書込なし
既存：backend/tests/integration/api/posts/test_list_posts.py:292 test_意味検索_queryに近い投稿がsimilarity付きで先頭に来る
build_post_search_textと同じFakeEmbedding.vector_forでtargetを先頭、similarity>0.99、cursorなし、Snapshot数不変
旧予定：#49
変更：Snapshot数の前後比較と削除モデルimportを除去し、API正常の返却順位/limit/similarity/null cursorを残す。
変更：最新両社境界とuser_id fixtureを反映し、同値時ID順/施策/半開期間は意味検索1メソッド内の同観点条件として扱う。
変更：旧案の固定直交ベクトルへ置換する必要性は未確定。現Fakeの決定的ベクトルも要件を満たすため、旧案の103/e1を無条件に新設しない。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-api-unauthenticated GET /api/v1/posts：UNAUTHENTICATED
予定：追加
根拠：docs/specs/features/posts/API.md:30,203 未認証のHTTP契約
規則：Backend §14.2：APIエラー行ごと1本
単位：Backend：1本
差分：現HEADの投稿APIテストに対応テスト未発見。共有gate単体とは別に投稿エンドポイントのHTTP契約を1本導く。
条件：認証Cookie欠落・不正・期限切れ、又はDB本人照合不成立
期待：401 UNAUTHENTICATED、共通形式でログインを求める
旧予定：#50
変更：backend/tests/integration/api/posts/test_list_posts.pyへ未認証エラー1メソッドを追加する。旧50のCookieなし要求を入力候補として、実GET /api/v1/postsの401/code/共通応答形式を確認する。
変更：gate関数を直接呼ぶ単体で代替せず、HTTP認証依存の接続を含む応答を検証する。条件差のパラメータ数は未確定。
編集先：backend/tests/integration/api/posts/test_list_posts.py


### posts-api-forbidden GET /api/v1/posts：MARKETER_FORBIDDEN
予定：追加
根拠：docs/specs/features/posts/API.md:27,30,204 権限不足のHTTP契約
規則：Backend §14.2：APIエラー行ごと1本
単位：Backend：1本
差分：現HEADの投稿APIテストに対応テスト未発見。ログイン所有のgate単体でHTTP契約の検証を代替できない。
条件：本人認証成立、有効なMarketerInfoなし
期待：403 MARKETER_FORBIDDEN、共通形式でマーケター権限不足を返す
旧予定：#51
変更：backend/tests/integration/api/posts/test_list_posts.pyへ権限不足エラー1メソッドを追加する。本人認証は成功させ有効marketerのない状態で実GET /api/v1/postsの403/code/共通形式を確認する。
変更：旧51の無効marketerを条件候補とし、APIの認可依存配線を含めて確認する。gate単体のロール状態直積は転載しない。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-api-invalid GET posts：INVALID_ARGUMENT
予定：統合
根拠：docs/specs/features/posts/API.md:109–116,205 引数/cursor不正
規則：Backend §14.2：APIのエラーごと1本
単位：Backend：1本
差分：同じ400エラーを4メソッドへ分割。別所有者テストはnew_accountが別会社を作るため同社別user禁止を証明していない。TTL・保存配列の範囲判定は廃止。
条件：型/範囲/期間/query排他/sort/order不正
条件：署名/現形式/種別/会社/型/条件Hash/明示sort-order不一致、旧一覧cursor
期待：400 INVALID_ARGUMENT、共通エラー形式
既存：backend/tests/integration/api/posts/test_list_posts.py:159 test_並び替えの指定不正_sortが未定義のとき400
unknown sortのstatus/code
既存：backend/tests/integration/api/posts/test_list_posts.py:166 test_カーソルの取り違え_別の並び順のcursorのとき400
明示sort差で400のみ
既存：backend/tests/integration/api/posts/test_list_posts.py:177 test_Snapshotカーソル_条件変更改ざん別所有者期限切れを400で拒否する
条件差/改ざん/別会社/30分後の400、後半code未検証
既存：backend/tests/integration/api/posts/test_list_posts.py:212 test_Snapshotカーソル_一覧種別と位置が不正な署名済みcursorも400で拒否する
Snapshot resourceと配列位置0/範囲外を400
旧予定：#52 / #r11 / #r12 / #r13
変更：159/166/177/212行を400の1メソッドの同観点条件へ集約しstatusと共通code/応答を各入力で確認する。
変更：別会社/改ざん/条件不一致は保持し、Snapshot位置0/配列範囲を値型不正（ID非正等）と旧形式へ変更する。
変更：30分後拒否を除去し、同社別userと期限なしの成功期待は続き正常へ移す。
変更：旧案24paramsは設計から必須24ケースとは確定しない。具体値一覧はRed承認前に確定する。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-api-campaign GET posts：CAMPAIGN_NOT_FOUND
予定：追加
根拠：docs/specs/features/posts/API.md:50–51,71,206 指定施策参照不可
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：正常施策フィルタは実在するが404の実テストなし。旧案2paramsは候補。
条件：指定施策不存在又は他社。通常初回/続き/意味検索でも毎回確認
期待：404 CAMPAIGN_NOT_FOUND、空成功への置換なし
旧予定：#53
変更：認証は成立する実DB状態で指定施策の参照不可を作り、HTTP404と共通エラーを検証する。
変更：続きでも施策を再確認する条件と意味検索時の施策確認を同じ公開エラーの条件一覧へ対応する。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-api-embedding GET posts：EMBEDDING_FAILED
予定：追加
根拠：docs/specs/features/posts/API.md:90–91,207 Embedding失敗のAPI変換
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：正常FakeEmbeddingはあるが失敗のAPI検証なし。
条件：意味検索のEmbeddingError
期待：伝播例外を共通ハンドラで500 EMBEDDING_FAILEDへ変換
旧予定：#54
変更：query要求でFakeEmbeddingを失敗させ、実APIの500/EMBEDDING_FAILED/共通形式を確認する。ServiceのAppError変換を前提にしない。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-api-internal GET posts：INTERNAL_ERROR
予定：追加
根拠：docs/specs/features/posts/API.md:93–97,208 DB内部障害
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：対象APIの内部障害テストなし。
条件：認証後の業務読取DB障害
期待：500 INTERNAL_ERROR、共通形式
旧予定：#55
変更：認証照合が成功した後の投稿読取境界へSQLAlchemyErrorを注入し、HTTP500/code/内部情報非露出を確認する。
変更：業務は読取専用なので書込原子性/移行テストの追加は導かれない。
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/support/db.py


### posts-repository-normal PostRepository.list_posts：正常
予定：追加
根拠：docs/specs/modules/POST_REPOSITORY.md:35–98 投稿ページ取得
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：test_post_repository.pyは現ツリーに存在しない。旧案FakeでSQLの抽出/順序を証明しない方針は適合。
条件：会社/PostFilter/PostPage(PostPosition)/必須正limit
期待：取得順PostRow、上限以内/空、書込なし、境界元再取得なし
旧予定：#62
変更：DB依存をFake/Mockへ差し替え、受けた取得結果からPostRowを構成して同順に返す公開正常を確認する。
変更：必須limitと値位置の公開引数を使い、SQL文字列・特定ORM呼び方を固定しない。SQLによる両社抽出/順序/limitはAPI正常で確認する。
編集先：backend/tests/unit/repositories/test_post_repository.py


### posts-repository-error PostRepository.list_posts：SQLAlchemyError
予定：追加
根拠：docs/specs/modules/POST_REPOSITORY.md:100–104 DB操作失敗
規則：Backend §14.2：物理例外型1本
単位：Backend：1本
差分：現単体テストなし。
条件：DB一覧取得失敗
期待：同一SQLAlchemyError伝播
旧予定：#63
変更：公開list_postsのDB実行境界に例外を注入し、同一例外と書込なしを確認する。実DB接続とSQL一致の要求は除外する。
編集先：backend/tests/unit/repositories/test_post_repository.py


### posts-cursor-issue issue_list_cursor：正常
予定：追加
根拠：docs/specs/modules/LIST_CURSOR.md:23–70 値cursor発行
規則：Backend §14.2：公開関数正常1本、例外なし
単位：Backend：1本
差分：test_list_cursor.pyは存在しない。旧案3paramsは型表を具体化した候補。
条件：正規化済みListCursor、posts/metricsの対応Position
期待：専用用途署名の不透明文字列。本人/TTL/保存IDなし
旧予定：#68
変更：発行結果を公開read関数で復元して入力境界/会社/条件/並び順の保持を確認する。
変更：posts完了/未完了とmetricsの型契約を同じ公開正常観点に対応し、計測バッチへ重複追加しない。
編集先：backend/tests/unit/services/test_list_cursor.py


### posts-cursor-read read_list_cursor：正常
予定：追加
根拠：docs/specs/modules/LIST_CURSOR.md:72–100 値cursor復元
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：旧Snapshot decoderテストを値cursorの実在テストとは扱えない。対象専用単体ファイルなし。
条件：正規専用署名/種別/会社/型、timezoneあり日時
期待：ListCursorとUTC位置、元行不要。取得条件とのHash比較はService
旧予定：#69
変更：正規署名の投稿/計測の境界を復元し、timezoneのUTC化・PV0・Noneの意味を公開戻り値で確認する。
変更：発行本人/有効期限/保存データの存在をfixture条件に追加しない。
編集先：backend/tests/unit/services/test_list_cursor.py


### posts-cursor-invalid read_list_cursor：AppError
予定：追加
根拠：docs/specs/modules/LIST_CURSOR.md:23–43,106–112 カーソル不正
規則：Backend §14.2：同じAppError型は1本
単位：Backend：1本
差分：旧案38paramsは必須ケース数を一意に決める規定ではない。型表の全不成立条件を対応づけるが38固定を撤回する。
条件：専用署名不成立/旧Snapshot/現在値形式不一致/種別差/会社差/Hash形式不正/境界型値不正/並び順不正
条件：整数へのbool・小数・文字列暗黙変換禁止、日時timezone必須、metrics sort/order=None
期待：AppError INVALID_ARGUMENT、cursor が正しくありません。
旧予定：#70
変更：正常署名の他項目を保ち不正属性を明示した入力一覧を作り、単一のAppErrorメソッドへ対応する。
変更：署名/用途不正と構造不正を混同せず、値型の検証へ到達するfixtureを用意する。計測用型の不正も投稿一次所有で検証する。
編集先：backend/tests/unit/services/test_list_cursor.py


### posts-service-normal PostService.list：正常
予定：追加
根拠：docs/specs/features/posts/modules/POST_SERVICE.md:36–123 一覧/意味検索構成
規則：Backend §14.2：公開メソッド正常1本
単位：Backend：1本
差分：test_post_service.pyは存在しない。APIテストを単体の代替と扱わない。旧案の正常5paramsは候補。
条件：AuthenticatedUserの取得済み有効marketer会社、通常初回/続き/意味検索
条件：UTC/空白正規化、sort/order復元、limit+1/返却末尾発行、意味検索DB外Embedding
期待：PostListView、最新表示値、意味検索と後続なし/空はcursorなし。Snapshot/その他書込なし
旧予定：#71
変更：Session/Repository/EmbeddingをFakeにし、会社の出所、正規化条件、値境界、limit+1、返却末尾の署名入力、参照終了を公開listから確認する。
変更：検索ではtrimした語をDB開始前にEmbeddingへ渡し、search_postsのlimitは表示上限、next=Noneとする。
変更：Fake結果の表示値変換を確認し、実SQLの順位/会社分離を証明したとは報告しない。
編集先：backend/tests/unit/services/test_post_service.py


### posts-service-app-error PostService.list：AppError全条件
予定：追加
根拠：docs/specs/features/posts/modules/POST_SERVICE.md:129–147 業務エラー
規則：Backend §14.2：コードによらず同じ物理型1本
単位：Backend：1本
差分：固定JSON testsは72だけでchangesが73–80を統合済み。現テストは存在しない。9本や25必須ケースへ復元する根拠なし。
条件：marketer=None
条件：query長さ不正、queryとcursor/sort/order各併用、sort/order許可値外、期間下限>=上限
条件：cursor署名/形式（旧含む）/会社/種別/境界型/sort/order不正、明示sort/order差、正規化Hash差
条件：指定施策参照不可
期待：AppErrorの各code/メッセージ、入力拒否時は業務読取なし、開始済み参照は終了
旧予定：#72 / #73 / #74 / #75 / #76 / #77 / #78 / #79 / #80
変更：同一AppError1メソッドで例外表129–147の全発生条件とcode/メッセージを入力一覧へ対応する。
変更：施策不在は初回だけでなく続き/意味検索の各経路にも対応し、開始後の参照終了と入力検証前の非取得を区別する。
変更：具体値/組合せ/実装名は承認前に確定し、旧params数を維持目標としない。
編集先：backend/tests/unit/services/test_post_service.py


### posts-service-embedding PostService.list：EmbeddingError
予定：追加
根拠：docs/specs/features/posts/modules/POST_SERVICE.md:50–51,148 検索Embedding生成失敗
規則：Backend §14.2：物理型1本
単位：Backend：1本
差分：現単体テストなし。APIの500変換とは別責務。
条件：Embeddingクライアント生成失敗
期待：元のEmbeddingErrorを同一伝播、DB開始前
旧予定：#81
変更：FakeEmbeddingの同一例外をlistから捕捉し、AppError化せずDB開始前に伝播することを確認する。
編集先：backend/tests/unit/services/test_post_service.py


### posts-service-db PostService.list：SQLAlchemyError
予定：追加
根拠：docs/specs/features/posts/modules/POST_SERVICE.md:72–75,149–151 DB操作失敗
規則：Backend §14.2：物理型1本
単位：Backend：1本
差分：開始/取得段階別の独立メソッドは不要。旧4paramsの具体値は例。
条件：参照開始/施策取得/投稿取得（通常・検索）失敗
期待：同一SQLAlchemyError。開始済み参照rollback/終了
旧予定：#82
変更：一つのSQLAlchemyErrorメソッドへ段階別入力を対応し、開始前失敗で未生成Sessionの終了を要求しない。
変更：取得中の失敗では開始済み参照のrollback/終了後に同じ例外が返ることを観測する。
編集先：backend/tests/unit/services/test_post_service.py


### posts-ui-query 投稿画面：検索語を入力する
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:50 検索語入力
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：requirementsの投稿12行の1。現FE結合テストなし。
条件：画面の検索語入力UIを編集
期待：入力値更新、操作に伴うAPIなし
旧予定：記載なし
変更：実画面入力と値保持、操作前後の通信履歴差0を確認する。parser/component単体で代替しない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-candidates 投稿画面：施策の候補を探す
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:51 施策候補検索
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：候補APIの具体入力/応答条件と現在の施策API正本の対応が未確定。
条件：施策候補UIで候補を探す
期待：施策API要求、候補応答後表示
旧予定：記載なし
変更：画面51行の1ケースを確保し、施策担当のAPI契約と通信mock/候補入力を確定後に作成する。候補取得と投稿取得の通信を分離観測する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：施策候補検索の具体条件・API正本の照合は施策担当へ依存

### posts-ui-select 投稿画面：施策を選ぶ
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:52 施策選択
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：既存結合テストなし。
条件：候補から施策確定
期待：選択施策でcursor除去、先頭取得/表示
旧予定：記載なし
変更：実候補の選択からcampaign_id付き/cursorなしの投稿要求と応答後の一覧を確認する。候補取得自体は51行へ対応する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-disclosure 投稿画面：詳細条件を開閉する
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:53 詳細条件開閉
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現テストなし。開と閉を別ケースへ分割しない。
条件：詳細条件開閉UIを操作
期待：公開期間入力の開閉、APIなし
旧予定：記載なし
変更：実画面で入力領域の開閉と通信なしを1ケースで確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-from 投稿画面：公開日の開始を入力する
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:54 公開開始日入力
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現テストなし。
条件：開始日入力
期待：入力値更新、APIなし
旧予定：記載なし
変更：開始日UIの値保持/通信なしを画面で確認する。UTC変換は取得操作の要求と併せて確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-to 投稿画面：公開日の終了を入力する
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:55 公開終了日入力
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現テストなし。
条件：終了日入力
期待：入力値更新、APIなし
旧予定：記載なし
変更：終了日UIの値保持/通信なしを画面で確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-search 投稿画面：検索を押す
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:56,66–70 検索適用
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：通常一覧/意味検索と日付/施策組合せから1ケースを選ぶ基準が設計行から一意でない。
条件：入力条件を適用
期待：cursor除去、入力条件で先頭取得、JST開始/翌日上限をUTC送信。意味検索ではsort/order/cursorなし
旧予定：記載なし
変更：56行の1ケースとしてどの取得モード/条件を使うか確認する。正常APIの入力差を画面側の直積ケースへ転載しない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：1行内の通常/意味検索と入力条件の具体化を確認待ち

### posts-ui-sort 投稿画面：並び順を変更する
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:57,70 並び順変更
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：4並び順を4独立ケースにする根拠なし。具体の変更前/後を確認する必要。
条件：通常一覧の並び順選択
期待：選択順序でcursorなし先頭要求と表示
旧予定：記載なし
変更：変更前後の並び順の具体条件を確認し、57行1ケースへ実UI選択/要求sort-order/応答表示を対応する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：独断の代表並び順選択を避け、具体条件を確認待ち

### posts-ui-clear 投稿画面：条件をクリアする
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:58 条件クリア
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現結合テストなし。
条件：検索語/施策/公開期間/cursorのある条件をクリア
期待：すべて解除、新しい順の先頭要求/表示
旧予定：記載なし
変更：入力/適用条件を持つ実画面でクリアし、解除された要求と応答後の入力/一覧を確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-next 投稿画面：次の20件を押す
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:59,153,177,184 続き取得
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：pendingの理由は維持。非空/空を複数ケースへ分割する根拠がなく、採用条件未確定。
条件：応答next_cursorを次の20件UIで送る
期待：条件保持、最大20件の置換。続き0件なら続きなし、読取中ページ移動無効
旧予定：#97
変更：59行1ケースの応答を非空/空のどちらにするか確認する。待機/空表示は同じ操作の期待へ紐付け、独立初期表示テストを作らない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：非空/空応答、具体条件の確認待ち

### posts-ui-first 公開済み投稿一覧：先頭へを押す
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:60 非空続きから先頭
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：旧案はこの明示行へ適合。実在FEテストなし。
条件：非空のcursor付き一覧
期待：cursorのみ除去、同条件先頭取得/表示
旧予定：#99
変更：旧案P条件を使う場合はJST2026-10-01〜31を09-30T15Z以上/10-31T15Z未満として通信で確認し、cursor未送信/施策/並び順保持と先頭応答後表示を同時検証する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-empty-first 続きなし：先頭へを押す
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:146,153–156 空の続きから先頭
規則：Frontend §21.2：別画面の明示行1ケース
単位：画面：1ケース
差分：99とは別の明示操作行。初期空状態の独立テストではない。
条件：cursor付き成功posts=[]
期待：続きなし表示/次ボタンなし、先頭操作でcursorのみ解除し条件保持
旧予定：#134
変更：続き空応答を画面に準備し先頭へを操作、解除された要求と新しい先頭表示を確認する。現在PostList.tsx:196–203の空表示はcursorを区別しないため新契約との差がある。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-unselected 投稿画面：施策未選択
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:91 候補未確定
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：現結合テストなし。
条件：施策名入力のまま未確定で適用
期待：施策欄に指定メッセージ、投稿取得なし/入力保持
旧予定：記載なし
変更：UIで未確定候補を入力して適用し、施策欄の文言/入力保持と投稿要求0を確認する。候補API通信と投稿取得を混同しない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-period 投稿画面：期間不備
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:92 公開期間逆転
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：同日をエラーにする仕様ではない。現結合テストなし。
条件：終了日が開始日より前
期待：終了日欄の指定文言、投稿取得なし/入力保持
旧予定：記載なし
変更：日付UIで逆転期間を作り適用、終了日エラーと通信なしを確認する。Backendの同値時刻不正をFE同日不正へ読み替えない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-candidate-error 投稿画面：候補取得失敗
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:93 候補失敗
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：APIステータス/通信拒否のどれをこの1ケースで使うか未確定。
条件：施策候補取得失敗
期待：候補領域へ失敗案内、投稿の成功空表示と区別
旧予定：記載なし
変更：施策候補の具体失敗条件を確認し、通信境界から候補領域エラーを再現する。status別の直積を作らない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：候補API失敗条件の具体化と施策担当との照合待ち

### posts-ui-recovery 投稿取得失敗：継続位置不正
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:219,223 自動先頭復帰
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：旧pending維持。初期Page/クライアント双方に契約はあるが2独立テストとする規定なし。現Page.tsx:15–24は拒否時に復帰しない。
条件：cursor付き400 INVALID_ARGUMENT
期待：cursorのみ解除、同条件先頭へ1回再取得、成功表示
旧予定：#101
変更：223行1ケースに対応する初期/クライアント経路と条件を確認する。server/client×statusのパラメータ積は撤回する。
変更：通信境界で最初のcursor付き400→同条件cursorなし成功を観測し、復帰要求が1回である期待を明記する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：初期/クライアント経路の1ケース対応の確認待ち

### posts-ui-invalid 投稿取得失敗：入力不備
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:224 cursorなし400
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：旧案の1ケース単位は適合、実在テストなし。
条件：cursorなし400 INVALID_ARGUMENT
期待：条件確認/再試行、空成功にしない、自動復帰なし
旧予定：#102
変更：画面取得の400を通信境界で返し、案内と再試行UI、追加の自動取得なしを確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-campaign-error 投稿取得失敗：施策参照不可
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:225 投稿取得404
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：補助候補/施策名取得失敗と投稿API失敗を区別する必要。
条件：404 CAMPAIGN_NOT_FOUND
期待：指定施策参照不可/条件変更の案内
旧予定：#103
変更：補助施策表示取得は成功させ、投稿APIだけを404にして指定領域の案内と成功空表示非置換を確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-embedding-error 投稿取得失敗：意味検索失敗
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:226 意味検索失敗
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：API/画面根拠は十分。Repository独立設計不足を理由にこの画面行まで除外しない。
条件：query検索が500 EMBEDDING_FAILED
期待：検索失敗案内/再試行
旧予定：#104
変更：検索UIからqueryを適用し、sort/order/cursorなしの要求と500後の検索失敗表示を確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-internal 投稿取得失敗：内部エラー
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:227 内部エラー表示
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：現結合テストなし。
条件：500 INTERNAL_ERROR
期待：投稿を読み込めませんでした。と再試行
旧予定：#105
変更：通信mockの500から指定領域の文言/再試行/空成功への非置換を画面で確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-network 投稿取得失敗：通信失敗
予定：追加
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:228 通信失敗表示
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：内部エラーと表示文が同じでも別の明示行。
条件：投稿通信reject
期待：投稿を読み込めませんでした。と再試行
旧予定：#106
変更：HTTPエラー応答とは別に通信失敗を再現し、指定領域の案内/再試行を確認する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx


### posts-ui-recovery-failure 投稿取得失敗：復帰失敗
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:219,229 復帰停止
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：400/404/500/通信×server/clientを作る根拠なし。共有navigationのlastAttemptはcursor付きのまま(:39)、復帰失敗ではURLも解除しない(:68–71)。
条件：復帰のcursorなし要求が未認証/権限不足以外で失敗
期待：取得失敗/再試行、cursor解除済み条件、復帰ループなし
旧予定：#107
変更：1ケースの具体復帰失敗条件/経路を確認する。条件保持と自動再取得停止を同じケースで確認する。
変更：復帰後のretryが古いcursorを再送する前提を取り除き、解除済み条件の保持を観測する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：復帰失敗の具体条件/経路を確認待ち

### posts-ui-unauthenticated 投稿取得失敗：未認証
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:219,230 ログイン案内
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：共有gateの単体はログイン所有だが本行は投稿表示契約。通常/復帰の独断選択は保留。
条件：投稿取得401 UNAUTHENTICATED
期待：認証エラー案内でログインを求める、復帰失敗より優先
旧予定：#108
変更：通常か復帰取得のどちらで401表示を確認するか決定し、本行1ケースへ対応する。gateのロール状態直積を転載しない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：取得経路と共通案内UIの確認待ち

### posts-ui-forbidden 投稿取得失敗：権限不足
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:219,231 権限案内
規則：Frontend §21.2：明示エラー行1ケース
単位：画面：1ケース
差分：画面行をログインのgate検証だけで充足した扱いにしない。
条件：403 MARKETER_FORBIDDEN
期待：権限エラー案内、復帰失敗より優先
旧予定：#109
変更：通常/復帰経路の条件を確認し、403の通信応答後にマーケター権限の案内を確認する1ケースを定義する。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：取得経路と共通案内UIの確認待ち

### posts-ui-retry 投稿取得失敗：再試行する
予定：判断待ち
根拠：docs/specs/features/posts/SCREEN_DESIGN.md:208,214 保持条件で再試行
規則：Frontend §21.2：明示操作行1ケース
単位：画面：1ケース
差分：通常失敗/復帰失敗の1ケースへの対応が未確定。
条件：失敗後に再試行UIを操作
期待：失敗条件で再取得、復帰失敗ならcursorなし
旧予定：#110
変更：どちらの失敗状態を使うか確認し、実UIから保持条件の要求/成功後画面を検証する。通常×復帰を独立2ケースにしない。
編集先：frontend/features/posts/tests/postList.integration.test.tsx
未確定：再試行の前提失敗状態の確認待ち

### posts-ui-no-independent-state 初期空表示/読込表示の独立追加
予定：範囲外
根拠：未確定
規則：Frontend §21.2/21.3：項目定義のみから独立ケースを追加する根拠なし
単位：Backend：本数未確定
差分：元tests配列に98/100は存在しない。項目定義の状態を独立テストへ復元しない。
条件：旧changesが98/100を除外
期待：空/読込は明示操作の結果/待機期待へ対応
旧予定：#98 / #100
変更：59/146等の操作期待へ必要な空表示と待機中無効を対応する。


### posts-snapshot-cleanup-delete SnapshotCleanup廃止
予定：削除
根拠：docs/specs/features/posts/modules/POST_SERVICE.md:98 Snapshot/書込禁止
規則：現契約に存在しない保存/cleanup検証を廃止
単位：独立追加の導出なし
差分：削除済みモデルを使い新仕様と両立しない。
条件：旧期限切れSnapshot101件
期待：業務読取からSnapshot保存/cleanupを除外
既存：backend/tests/integration/api/posts/test_list_posts.py:255 test_SnapshotCleanup_先頭Pageで期限切れを100件まで削除しItemもCascadeする
Snapshot101件+Itemを保存しGET後に1件ずつ残ることを確認
旧予定：#r14
変更：255–278のcleanupテストと専用Snapshot/Item fixture・不要importを削除する。DB移行/空schema確認テストへ置換しない。
編集先：backend/tests/integration/api/posts/test_list_posts.py


### posts-search-repository-design-gap PostRepository.search_posts：独立単体の導出
予定：判断待ち
根拠：未確定
規則：Backend §14.2：公開メソッド定義/例外表が必要
単位：Backend：本数未確定
差分：POST_SERVICE.md:19,53とposts/API.md:73,123は既存search_posts利用を定義するがクラスの公開引数/例外表を補わない。旧文書からの補完は禁止。
条件：現POST_REPOSITORY公開一覧はlist_posts/summarize_total/list_campaign_metricsのみ
期待：検索API正常とPostService.listの既存依存呼出しは根拠あり。Repository独立の正常/例外本数は未確定
旧予定：記載なし
変更：Repository.search_postsの独立テストが今回必要なら現設計の公開メソッド/例外型を確認する。API49/Service71の検索経路は先に評価可能として保持する。
編集先：backend/tests/unit/repositories/test_post_repository.py
未確定：現クラス正本の独立公開定義/例外表不足

### posts-detail-design-gap GET posts/{post_id} / PostService.detail / get_published/get_tracking
予定：判断待ち
根拠：未確定
規則：API関連ケース/エラーとクラス公開定義の不足を旧仕様から補完しない
単位：Backend：本数未確定
差分：4既存の振る舞いを確認済み。ただし現API/クラスの正常/エラー導出行がなく、詳細の追加/例外統合/仕様変更を一意に決められない。画面一覧SCREEN_INDEX:19も詳細操作の完全な画面設計ではない。
条件：詳細APIとService/Repositoryは実装に存在。現posts APIはGET一覧1件のみ、PostService公開一覧はlistのみ
期待：既存詳細を維持。作成者user移行と企業境界への影響は保留
既存：backend/tests/integration/api/posts/test_get_post.py:18 test_詳細_UTM付きURLと計測状況と施策を返す
本文/施策/UTM/pendingを200
既存：backend/tests/integration/api/posts/test_get_post.py:34 test_詳細_他社の投稿のとき404_POST_NOT_FOUND
new_accountの他社投稿を404/code
既存：backend/tests/integration/api/posts/test_get_post.py:45 test_未公開の投稿の詳細_公開状態がfailedなら404_POST_NOT_FOUNDになる
Request FAILEDで404/code
既存：backend/tests/integration/api/posts/test_get_post.py:58 test_Archive後の投稿詳細_施策がArchive済みでもArchive日時を返す
archive後200と日時
旧予定：記載なし
変更：4既存テスト本体の期待を維持し、共通fixtureのuser_id参照修正は準備として分離する。
変更：詳細を今回の企業境界/認可変更へ含める範囲と正本の公開契約を確認後、必要な変更/統合を決める。旧docs/v.0.1を復元して根拠にしない。
編集先：backend/tests/integration/api/posts/test_get_post.py
編集先：backend/tests/unit/services/test_post_service.py
編集先：backend/tests/unit/repositories/test_post_repository.py
編集先：backend/tests/support/db.py
未確定：詳細API関連ケース/エラー/クラス公開定義が現正本に不足

### posts-publish-user-design-gap 投稿公開保存/作成者ユーザー参照
予定：判断待ち
根拠：docs/specs/DATABASE.dbml:259–279,427–462 created_by_user_id/要求者user_id
規則：DB列変更だけから独立DBテストを増設しない。公開API/クラス単位の導出は保留
単位：Backend：本数未確定
差分：現testsにXPostApprovalService/publish/insert_publishedのテストなし。製品NewPost.marketer_id/insert_publishedのcreated_by_marketer_id(:37–42,107–149)、x_post_approval.py:77–105が旧参照。contentは方針/未決事項を記載するが新業務Serviceの公開定義/物理例外表と公開APIは未整備。
条件：TerminalToolMeta.user_idが実行者、会社/操作権限は要求単位依存（confirm/content.md:73）
条件：投稿/Embedding/UTM/計測予定の同時保存、X外部成功を先行保存（同:195–208,268–288）
期待：投稿作成者/Request要求者は本人user_id、Role IDと区別。X再送なし。新経路の公開契約は未確定
旧予定：記載なし
変更：本人ID/Role ID/会社を区別した保存値と既存読取fixtureを移行する対象として記録する。DB列だけの独立保存/移行テストは追加しない。
変更：公開操作キー/冪等性Requestと提示Item・回答受付の対応、保存復旧入口、新業務Service公開正常/物理例外型を確定後にテスト導出を行う。
変更：Confirm/Task共通部分はチャット所有へ依存し、旧HTTP承認/専用Turn/自動DB再試行の契約を新公開経路へコピーしない。
編集先：backend/tests/unit/services/test_x_post_approval.py
編集先：backend/tests/unit/repositories/test_post_repository.py
未確定：公開API・新業務Service/insert_published公開定義と例外表不足。confirm/content.md:282–288の接続判断未確定

### posts-user-fixture-preparation 既存投稿・計測APIテストの共有user参照fixture
予定：変更 準備のみ
根拠：docs/specs/DATABASE.dbml:222–240,259–279,386–401,427–462 作成者/会話所有者/要求者のuser参照
規則：既存テストの準備変更。独立DB準備テストを追加しない
単位：独立追加の導出なし
差分：support/db.py:105–199の旧created_by_marketer_id/Session.marketer_id/Request.marketer_idが現モデルと不一致。新規テスト本数ではなく既存準備の変更。
条件：既存APIテストがtests/support/db.pyのinsert_campaign/insert_postを利用
期待：本人user_idとRole IDを区別した準備で、既存のHTTP/業務期待へ到達する
旧予定：記載なし
変更：backend/tests/support/db.pyのinsert_campaign(:105)とinsert_post(:145)で作成者/Session/Requestの参照を本人user_idへ変更し、呼出し側の会社/Role/本人IDを明示して取り違えを防ぐ。
変更：投稿一覧test_list_posts.py:36–347、投稿詳細test_get_post.py:18/34/45/58、計測test_get_metrics.py:40–298が利用する共有準備へ反映する。詳細4本のHTTP/業務期待は変更しない。新しいDB準備テストは作成しない。
編集先：backend/tests/support/db.py
編集先：backend/tests/integration/api/posts/test_list_posts.py
編集先：backend/tests/integration/api/posts/test_get_post.py
編集先：backend/tests/integration/api/metrics/test_get_metrics.py


## 計測
会社/公開期間全体の再集計と施策集計ライブページ、MetricsService.report、PostRepository.summarize_total/list_campaign_metricsの一次所有、計測画面の全明示操作/エラー。Cron/外部計測収集は今回仕様変更外として既存維持。
集計：Backend確定分13本、画面確定分17ケース。未確定：Backend=true、画面=false。
- Red編集予定：backend/tests/integration/api/metrics/test_get_metrics.py (既存)
- Red編集予定：backend/tests/support/db.py (既存)
- Red編集予定：backend/tests/unit/repositories/test_post_repository.py (新規)
- Red編集予定：backend/tests/unit/services/test_metrics_service.py (新規)
- Red編集予定：frontend/features/metrics/tests/metricsReport.integration.test.tsx (新規)
### metrics-api-first GET /api/v1/metrics：計測結果の閲覧
予定：統合
根拠：docs/specs/features/metrics/API.md:19,27–30,98–107,128–151 全体と施策先頭
規則：Backend §14.2：関連ケース行1本
単位：Backend：1本
差分：5既存は同じ正常1行の分割。現在は同一要求内の並行更新を再現せず、両社境界不一致や同社別作成者・施策別全属性の検証不足。旧案mixedは同一可視性を実DBで確認する計画で適切。
条件：Post/Campaign両方会社一致、公開成功、作成者限定なし、archive含む、UTC半開期間
条件：completedのみ合算、pending/failed件数保持、対象0、PV0、PV/ID降順、limit+1
条件：1要求内summary/集計/施策参照情報を同じREPEATABLE READで取得
期待：200、ページに依存しない全体summary、施策先頭/次cursor、0件では全計数0/率null/空/next=null
既存：backend/tests/integration/api/metrics/test_get_metrics.py:40 test_計測結果集計_期間内の完了件数とlanding_rateを施策別に返す
完了2/pending1、全体投稿3/PV200/率0.2と施策ID
既存：backend/tests/integration/api/metrics/test_get_metrics.py:59 test_計測結果集計_投稿がないとき0件でlanding_rateはnull
投稿0/率nullのみ
既存：backend/tests/integration/api/metrics/test_get_metrics.py:67 test_Archive後の計測集計_施策がArchive済みでも投稿数1とArchive日時を返す
archive後の件数/施策/archive日時
既存：backend/tests/integration/api/metrics/test_get_metrics.py:217 test_空期間はzero_summaryと空campaignsを返す
2099–2100のUTC正規化、全summary0/率null/空施策/nextなし
既存：backend/tests/integration/api/metrics/test_get_metrics.py:243 test_状態混在summaryはcompletedだけのMetrics値を集計する
completed/pending/failed、failed部分値999を除外した全体summary、archiveなし
旧予定：#56
変更：5既存条件を正常閲覧1メソッドの同観点入力へ統合し、全体/施策両方の6計数/率/タイトル/archive/limit/cursorを保持する。
変更：両社不一致・他社・公開失敗/別operation除外、同社別user/アーカイブ包含を同じ正常ケースのデータへ反映する。
変更：最初の業務SELECTの可視状態確定後に別接続で計測値/施策名更新をcommitし、その要求内のsummary/ページ/参照が同じ旧可視状態となることを確認する。認証SELECTと業務SELECTを区別する。
変更：旧案5paramsは必要ケース数と確定しない。公開期間端/PV同値ID順/0対象/未完了部分値を同じ正常契約へ対応する。
編集先：backend/tests/integration/api/metrics/test_get_metrics.py
編集先：backend/tests/support/db.py


### metrics-api-continue GET metrics：続きの閲覧
予定：変更
根拠：docs/specs/features/metrics/API.md:20,30,95–107,130,149 ライブ再集計ページ
規則：Backend §14.2：関連ケース行1本
単位：Backend：1本
差分：112行の固定保証がliveと逆。138行は正常/例外2観点を同じメソッドに混在。旧retiredには112行の実在固定テストが漏れている。
条件：同じ公開期間のMetricsPosition境界、limit変更可
条件：ページ間更新/境界元不在/同社別user/時間経過/正常空ページ
期待：要求ごと全体再集計、現在のPV/ID境界後、空ページにもsummary。1要求内整合、ページ間固定保証なし
既存：backend/tests/integration/api/metrics/test_get_metrics.py:93 test_campaignをPV降順とID降順で複数Page取得する
PV20同値のID順からPV10、3ページのsummary一致（更新なし）
既存：backend/tests/integration/api/metrics/test_get_metrics.py:112 test_Page間でMetricsとCampaignを更新してもsummaryとprojectionが固定される
全PV9999と施策名/archiveを変更しても古いsummary600/施策PV200/古名を要求
既存：backend/tests/integration/api/metrics/test_get_metrics.py:138 test_期間をUTCへ正規化し異なる期間のcursorを拒否する
同値UTC期間の続き成功と異なるtoの400を1メソッドで確認
旧予定：#57
変更：93行を続き正常1メソッドの基礎として112行の更新準備と138行の同値UTC成功条件を統合する。138行の不一致400はmetrics-api-invalidへ移す。
変更：112行のページ間古いsummary/名前/PV固定期待を削除し、今回の全体再集計と現在の値境界後だけを期待する。全施策9999に更新すれば過去境界300より後は空でも全体29997を返す。
変更：空施策ページでもsummary保持/nextなし、境界元の再取得不要、同PV境界ID、PV0を同じ続き正常観点へ対応する。
変更：別会社拒否と同社別user成功を区別し、時間経過やlimit変更だけでは拒否しない。
編集先：backend/tests/integration/api/metrics/test_get_metrics.py
編集先：backend/tests/support/db.py


### metrics-api-unauthenticated GET /api/v1/metrics：UNAUTHENTICATED
予定：追加
根拠：docs/specs/features/metrics/API.md:29,197 未認証のHTTP契約
規則：Backend §14.2：APIエラー行ごと1本
単位：Backend：1本
差分：現HEADの計測APIテストに対応テスト未発見。共有gate単体のログイン所有と別に、計測APIのHTTPエラーを1本導く。
条件：認証Cookie欠落・不正・期限切れ、又はDB本人照合不成立
期待：401 UNAUTHENTICATED、共通形式でログインを求める
旧予定：#58
変更：backend/tests/integration/api/metrics/test_get_metrics.pyへ未認証エラー1メソッドを追加する。旧58のCookieなしを入力候補とし、実GET /api/v1/metricsの401/code/共通応答形式を検証する。
変更：gate単体で代替せず、実HTTPの認証依存接続も含めて確認する。条件差のパラメータ数は未確定。
編集先：backend/tests/integration/api/metrics/test_get_metrics.py


### metrics-api-forbidden GET /api/v1/metrics：MARKETER_FORBIDDEN
予定：追加
根拠：docs/specs/features/metrics/API.md:26,29,198 権限不足のHTTP契約
規則：Backend §14.2：APIエラー行ごと1本
単位：Backend：1本
差分：現HEADの計測APIテストに対応テスト未発見。計測エンドポイントの403は共有gate単体と別の公開契約。
条件：本人認証成立、有効なMarketerInfoなし
期待：403 MARKETER_FORBIDDEN、共通形式でマーケター権限不足を返す
旧予定：#59
変更：backend/tests/integration/api/metrics/test_get_metrics.pyへ権限不足エラー1メソッドを追加する。本人認証を成立させ、有効marketerなしの実GETで403/code/共通形式を確認する。
変更：旧59の無効marketerを条件候補として、HTTP認可依存の配線を確認する。gate単体のロール状態直積は転載しない。
編集先：backend/tests/integration/api/metrics/test_get_metrics.py
編集先：backend/tests/support/db.py


### metrics-api-invalid GET metrics：INVALID_ARGUMENT
予定：統合
根拠：docs/specs/features/metrics/API.md:93–96,199 入力/継続位置不正
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：3既存で同エラー分割、成功混在。別所有者は別会社のfixture。期限/配列範囲判定は新契約から削除。
条件：引数型/値/期間不正、署名/現形式/会社/種別/型/公開期間Hash不一致、旧一覧cursor
期待：400 INVALID_ARGUMENT、共通形式
既存：backend/tests/integration/api/metrics/test_get_metrics.py:83 test_limit境界を検証する
limit0/1/50/51のstatus、400 code、成功時next存在。正常/異常を混在
既存：backend/tests/integration/api/metrics/test_get_metrics.py:138 test_期間をUTCへ正規化し異なる期間のcursorを拒否する
to変更400/codeと同値期間200
既存：backend/tests/integration/api/metrics/test_get_metrics.py:169 test_cursorの別所有者_resource_期限_改ざんを拒否する
別会社/種別/配列位置0/範囲外/改ざん/30分経過を一括400/code
旧予定：#60
変更：limit0/51と期間差/署名/会社/種別/値型/旧形式を単一400メソッドへ集約し共通応答を確認する。limit1/50成功と同値UTC成功は正常へ移す。
変更：旧Snapshot decoder/署名を現形式に替え、配列位置の範囲外拒否を除去し、型/値不正へ置換する。
変更：時間経過と同社別利用者の成功は続き正常へ移す。会社不一致拒否は保持する。旧14paramsを必須14ケースと扱わない。
編集先：backend/tests/integration/api/metrics/test_get_metrics.py
編集先：backend/tests/support/db.py


### metrics-api-internal GET metrics：INTERNAL_ERROR
予定：追加
根拠：docs/specs/features/metrics/API.md:77–81,200 集計DB障害
規則：Backend §14.2：APIエラー1本
単位：Backend：1本
差分：実API内部障害テストなし。
条件：認証後の業務集計DB障害
期待：500 INTERNAL_ERROR、共通形式
旧予定：#61
変更：認証後の業務集計境界にSQLAlchemyErrorを注入し、500/code/内部情報非露出を検証する。
変更：読取専用なので書込原子性の新規テストは導かれない。
編集先：backend/tests/integration/api/metrics/test_get_metrics.py
編集先：backend/tests/support/db.py


### metrics-repository-total PostRepository.summarize_total：正常
予定：追加
根拠：docs/specs/modules/POST_REPOSITORY.md:106–143 全体集計
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：現製品はsummarizeで全施策dictを返す。新メソッド/専用unitファイルなし。投稿側で重複計数しない。
条件：会社とUTC半開期間。cursor/limitを全体集計へ適用しない
期待：MetricsSummary、completedのみ値合算、空は0/None、丸めなし
旧予定：#64
変更：DB Fakeの取得集計から公開MetricsSummaryへの変換を確認し、SQL集計実動作はmetrics-api-firstへ委ねる。
変更：PostRepoクラスでも計測業務の一次所有に配置する。旧案PV710/流入81は候補であり1ケース必須値ではない。
編集先：backend/tests/unit/repositories/test_post_repository.py


### metrics-repository-total-error PostRepository.summarize_total：SQLAlchemyError
予定：追加
根拠：docs/specs/modules/POST_REPOSITORY.md:145–149 全体集計DB操作失敗
規則：Backend §14.2：物理型1本
単位：Backend：1本
差分：現単体なし。
条件：全体集計取得失敗
期待：同一SQLAlchemyError
旧予定：#65
変更：DB依存の集計失敗を公開メソッドから同一例外伝播することをFake/Mockで確認する。
編集先：backend/tests/unit/repositories/test_post_repository.py


### metrics-repository-page PostRepository.list_campaign_metrics：正常
予定：追加
根拠：docs/specs/modules/POST_REPOSITORY.md:151–193 集計後値境界ページ
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：現製品summarizeは全施策取得。新ページメソッドとunitなし。
条件：会社/期間/MetricsPosition又はNone/必須limit
期待：取得順のCampaignMetricsRow、対象投稿ありのみ、0PV含む、空正常
旧予定：#66
変更：DB Fakeから得た施策/集計の公開戻り値構成を確認する。集計後のPV/ID境界とlimitの実SQL効果はAPI正常で確認する。
変更：SQL文字列/ORM呼び方/全件読み後のアプリ内ページングの固定を避ける。
編集先：backend/tests/unit/repositories/test_post_repository.py


### metrics-repository-page-error PostRepository.list_campaign_metrics：SQLAlchemyError
予定：追加
根拠：docs/specs/modules/POST_REPOSITORY.md:195–199 集計ページDB操作失敗
規則：Backend §14.2：物理型1本
単位：Backend：1本
差分：現単体なし。
条件：施策集計ページ取得失敗
期待：同一SQLAlchemyError伝播
旧予定：#67
変更：Fake/MockのDB取得境界へ同一例外を注入して公開メソッドからの伝播を確認する。
編集先：backend/tests/unit/repositories/test_post_repository.py


### metrics-service-normal MetricsService.report：正常
予定：追加
根拠：docs/specs/features/metrics/modules/METRICS_SERVICE.md:36–115 毎要求の集計構成
規則：Backend §14.2：公開正常1本
単位：Backend：1本
差分：test_metrics_service.pyは存在しない。旧案正常は先頭rows0/2/3中心で、続き利用/Hash正規化と毎ページ再集計の委譲も対応が必要。
条件：AuthenticatedUserの有効marketer会社、UTC期間、metrics cursor、limit
条件：READ ONLY/REPEATABLE READ、全体→集計ページlimit+1→表示IDだけreferences
期待：全体summary保持、表示上限/末尾cursor、空にも全体、取得後参照終了、Snapshot書込なし
旧予定：#83
変更：Fake依存で会社の出所/UTC期間Hash/metrics種別・MetricsPosition利用/limit+1/返却末尾を確認する。
変更：summaryの取得をcursor有無によらず毎回委譲し、表示対象IDだけの施策参照、同じ参照transaction設定と終了を観測する。
変更：実DBの同一可視性の証明はAPIへ委ね、設定用の固定SQL文字列は要求しない。
編集先：backend/tests/unit/services/test_metrics_service.py


### metrics-service-app-error MetricsService.report：AppError全条件
予定：追加
根拠：docs/specs/features/metrics/modules/METRICS_SERVICE.md:121–130 業務エラー
規則：Backend §14.2：同一物理型1本
単位：Backend：1本
差分：tests配列は84のみ。85–87はchanges統合元。現実体なし。4独立メソッド/12必須paramsの復元は不要。
条件：marketerなし、期間下限>=上限
条件：cursor署名/現形式（旧含む）/会社/種別/境界型不正、sort/orderがNone以外、正規化期間Hash差
期待：AppErrorの各code/メッセージ、業務DB取得前拒否
旧予定：#84 / #85 / #86 / #87
変更：121–130の全発生条件を1 AppErrorメソッドの入力一覧へ対応する。
変更：旧84のcode/条件別例外分割を復活させず、具体条件とメッセージ/DB非取得を各入力で識別する。
編集先：backend/tests/unit/services/test_metrics_service.py


### metrics-service-db MetricsService.report：SQLAlchemyError
予定：追加
根拠：docs/specs/features/metrics/modules/METRICS_SERVICE.md:66–69,131–134 開始/集計/参照障害
規則：Backend §14.2：物理型1本
単位：Backend：1本
差分：専用unitなし。段階差をメソッド分割する必要なし。
条件：読取専用transaction開始、全体集計、集計ページ、表示施策参照失敗
期待：同一SQLAlchemyError、開始済みrollback/終了
旧予定：#88
変更：段階別失敗を1物理型メソッドへ対応し、未開始と開始後の解放期待を区別する。
変更：成功した一部読取をDB書込済みの原子性テストと混同しない。
編集先：backend/tests/unit/services/test_metrics_service.py


### metrics-ui-from 計測画面：開始日を入力する
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:51 開始日入力
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：requirements計測5行の1、実テストなし。
条件：開始日UI入力
期待：入力値更新、APIなし
旧予定：記載なし
変更：実画面の入力値保持と通信履歴差0を確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-to 計測画面：終了日を入力する
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:52 終了日入力
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現結合テストなし。
条件：終了日UI入力
期待：入力値更新、APIなし
旧予定：記載なし
変更：実画面の入力値保持と通信なしを確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-apply 計測画面：適用を押す
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:53,62–64 公開期間適用
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現結合テストなし。
条件：公開期間入力後適用
期待：cursor除去、JST開始以上/終了翌日未満のUTC期間で先頭取得/表示
旧予定：記載なし
変更：期間UIと適用操作から要求のUTC半開境界/cursor除去を確認し、モック応答後の全体/施策表示を確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-all 計測画面：全期間を押す
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:54,84 全期間
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現結合テストなし。
条件：公開期間が指定済み
期待：期間/cursor解除、全期間先頭の要求/表示
旧予定：記載なし
変更：期間付き画面から全期間UIを押し、要求期間/cursor未送信、入力解除、応答後のsummary/施策を確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-next 計測画面：次の20件を押す
予定：判断待ち
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:55,86,171–175,196,203 ページと全体更新
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：非空/空/全体0の複数条件の選定未確定。初期状態やserver/clientの独立テストに分割しない。
条件：next_cursorを次の20件UIで利用
期待：期間保持、施策ページ置換、同じ応答の新summary表示。続き0と全体0を区別
旧予定：#111
変更：55行の1ケースの応答条件を確認し、通信のcursor/期間/limitと画面のページ/全体更新を同時に検証する。
変更：待機表示/ページ移動無効/成功空の判定を操作期待へ結び付ける。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx
未確定：非空/空/全体0応答の具体条件を確認待ち

### metrics-ui-first 計測結果一覧：先頭へを押す
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:56 通常続きから先頭
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：旧案行対応は適合、実テストなし。
条件：非空の続きページ
期待：cursorのみ除去、期間保持、新しい全体/施策表示
旧予定：#113
変更：期間付き続きページから先頭へ操作しcursor未送信/UTC期間保持/limit20、応答後の新summaryと施策ページを確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-empty-first 続きなし：先頭へを押す
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:164,171–175 空続きから先頭
規則：Frontend §21.2：別画面の明示行1ケース
単位：画面：1ケース
差分：113と別行で適合。現MetricsReport.tsx:353–356はcampaigns空だけで全体0の文言を出す。
条件：cursor付きcampaigns=[]かつsummary.post_count>=1
期待：続きなしと応答summary保持、先頭で同期間/新summary
旧予定：#135
変更：空続きの画面を準備して先頭へ操作し、cursorだけ除去した要求と新summary/施策を確認する。全体0の誤表示と旧summary固定を検出する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-zero-first 対象期間の該当なし：先頭へを押す
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:126,133–137 全体0から先頭
規則：Frontend §21.2：別画面の明示行1ケース
単位：画面：1ケース
差分：初期全体0状態の独立テストとは別。明示操作126行に対応。
条件：cursor付き全体summary.post_count=0
期待：全計数0/率—の画面からcursorだけ解除、期間保持で先頭取得
旧予定：#136
変更：全体0かつcursor付き状態から先頭へを押し、期間保持/解除要求/応答後の施策とsummaryを確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-period-error 計測画面：期間不備
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:101 終了日逆転
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現結合テストなし。同日を不正へ拡張しない。
条件：終了日<開始日
期待：終了日欄へ指定文言、取得なし、入力保持
旧予定：記載なし
変更：日付UIで逆転期間を適用し、指定欄/文言と通信なしを確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-recovery 計測取得失敗：継続位置不正
予定：判断待ち
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:238,242 先頭へ自動復帰
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：pending維持。server/client両対応の仕様を2独立テストにする根拠はない。現Page.tsx:14は失敗をそのまま返す。
条件：cursor付き400 INVALID_ARGUMENT
期待：cursorのみ解除、同期間先頭を1回取得、成功表示
旧予定：#115
変更：初期/クライアントの経路選定を確認後、400→同期間cursorなし成功と復帰1回を通信境界で検証する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx
未確定：242行1ケースの経路/具体条件確認待ち

### metrics-ui-invalid 計測取得失敗：入力不備
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:243 cursorなし400
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：旧案行対応適合、実テストなし。
条件：cursorなし400 INVALID_ARGUMENT
期待：期間確認/再試行、全体0への非置換
旧予定：#116
変更：通信mockで400を返し指定領域の期間案内/再試行、追加自動取得なしと成功0への非置換を確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-internal 計測取得失敗：内部エラー
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:244 内部エラー
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現結合テストなし。
条件：500 INTERNAL_ERROR
期待：計測結果を読み込めませんでした。と再試行
旧予定：#117
変更：実画面で500モック応答後の指定文言/再試行/全体0非置換を確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-network 計測取得失敗：通信失敗
予定：追加
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:245 通信失敗
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：500と同文言でも別明示行。
条件：計測通信reject
期待：計測結果を読み込めませんでした。と再試行
旧予定：#118
変更：通信境界のrejectを使い、エラー領域/再試行を画面で確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx


### metrics-ui-recovery-failure 計測取得失敗：復帰失敗
予定：判断待ち
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:238,246 復帰停止
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：400/500/通信×server/clientの直積を作らず具体化待ち。共有lastAttempt/URLのcursor保持は新契約と差。
条件：cursorなし復帰要求が401/403以外で失敗
期待：取得失敗/再試行、cursor解除済み条件、ループなし
旧予定：#119
変更：復帰失敗の1具体条件/経路を確認する。自動取得停止と期間保持/cursor解除を同じ行の期待へ対応する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx
未確定：復帰失敗条件と経路の確認待ち

### metrics-ui-unauthenticated 計測取得失敗：未認証
予定：判断待ち
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:238,247 ログイン案内
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：gateそのものはログイン所有、ここは画面表示。通常/復帰の条件未確定。
条件：401 UNAUTHENTICATED
期待：ログインを求める案内、復帰失敗より優先
旧予定：#120
変更：画面の401表示を通常/復帰どちらで検証するか確認し、1行1ケースを定義する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx
未確定：経路/共通認証案内UIの確認待ち

### metrics-ui-forbidden 計測取得失敗：権限不足
予定：判断待ち
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:238,248 権限案内
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：現結合テストなし、旧pending理由維持。
条件：403 MARKETER_FORBIDDEN
期待：マーケター権限が必要な案内、復帰失敗より優先
旧予定：#121
変更：通常/復帰の具体条件を確認して1ケースを定義し、通信応答後の権限エラー案内を確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx
未確定：経路/共通権限案内UIの確認待ち

### metrics-ui-retry 計測取得失敗：再試行する
予定：判断待ち
根拠：docs/specs/features/metrics/SCREEN_DESIGN.md:227,233 保持期間で再試行
規則：Frontend §21.2：明示行1ケース
単位：画面：1ケース
差分：通常失敗/復帰失敗のどちらを使うか未確定。
条件：取得失敗後に再試行UI
期待：失敗した期間で再取得。復帰失敗ならcursorなし
旧予定：#122
変更：失敗の前提条件を確認し、再試行要求と応答後の新summary/施策の表示を1ケースで確認する。
編集先：frontend/features/metrics/tests/metricsReport.integration.test.tsx
未確定：再試行の前提状態の確認待ち

### metrics-no-independent-state 初期全体0/読込表示の独立追加
予定：範囲外
根拠：未確定
規則：Frontend §21.2/21.3：項目定義だけから独立追加不要
単位：Backend：本数未確定
差分：元tests配列には存在しない。状態の独立テストへ戻す根拠なし。
条件：旧changesが112/114を除外
期待：明示操作行の結果として空/待機を確認
旧予定：#112 / #114
変更：55/126/164行等の期待へ対応し、初期表示専用ケースは増設しない。


### metrics-snapshot-cleanup-delete 計測SnapshotCleanup廃止
予定：削除
根拠：docs/specs/features/metrics/modules/METRICS_SERVICE.md:90 Snapshot/書込禁止
規則：現契約から廃止
単位：独立追加の導出なし
差分：削除済みモデルと新読取契約に不適合。
条件：期限切れSnapshot101件
期待：Snapshot保存/cleanupを除外
既存：backend/tests/integration/api/metrics/test_get_metrics.py:275 test_先頭Pageで期限切れSnapshotを100件まで削除する
Snapshot/Item101件を保存しGET後各1件を期待
旧予定：#r15
変更：275–298のテストと専用Snapshot fixture/importを削除する。書込なしの独立DBテストへ置換しない。
編集先：backend/tests/integration/api/metrics/test_get_metrics.py


### metrics-existing-collection 外部計測収集/Cron/評価記憶の既存契約
予定：維持
根拠：未確定
規則：今回仕様変更に触れない既存は維持
単位：Backend：本数未確定
差分：test_metric_collection_service.py等は存在するが今回の一覧/集計差分を理由に変更する対象ではない。本体/fixture編集をこの行では予定しない。本体の全評価は対象外。
条件：計測収集/再試行/外部Provider/Cron
期待：既存契約維持
旧予定：記載なし
未確定：収集/Cron全体の本体照合は今回範囲外

## デモデータ
公開main/run/seed_demoを一つのデモ業務として評価。既存UserIDで12会話投入、重複抑止、ローカル削除/投入の一括確定、identity保全。旧plan active8メソッド32ケースと除外124/125・統合128を実JSONで照合する。
集計：Backend確定分8本、画面確定分0ケース。未確定：Backend=false、画面=false。
- Red編集予定：backend/tests/unit/scripts/test_demo_dataset.py (新規)
### demo-main-normal main：公開正常
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:30-60 引数解析・確定済みJSON出力・正常終了
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：旧active1メソッド2ケース（seed21/clear-none）。実装359-365は--marketer-idと既定値を使う。main単体は未実在。公開正常1本の必要性は確定し旧案と一致。旧2ケースの採用は未承認。
条件：seed/resetは正のUserID必須、clearは省略可。runは確定済み結果を返す
期待：runへ操作/UserIDを渡し、結果と等価なJSONをstdoutに出して終了0
旧予定：#123
変更：run差替えで引数委譲・stdout JSON・正常終了を確認する公開正常1methodを追加する候補
変更：旧seed21/clear-noneの採用条件を確認後、具体テスト名とケース数を確定。DB準備をmainに持ち込まない
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。操作/投入結果の組合せ・旧2ケースの採用・具体名は未承認。必要1本の根拠不足ではなく詳細未承認。テスト編集承認・実施済みを意味しない

### demo-main-failure-excluded main：旧CLI引数失敗/実行失敗の独立単体
予定：範囲外
根拠：docs/specs/modules/DEMO_DATASET.md:41-62 終了コード表。mainの物理例外表は存在しない
規則：Backend §14.2：例外表の例外型ごと1。終了コードごとの増設規定なし
単位：独立追加の導出なし
差分：旧plan.changesの除外を確認。tests配列には124/125なし。終了コード仕様を消去する意味ではなく、終了コードから単体本数を作らない判断。mainに例外表を追加する必要性は設計担当の判断事項。
条件：構文・必須不備は終了2
条件：run失敗は成功JSONなしで終了1
期待：仕様は存在するが独立例外単体の本数根拠は別
旧予定：#124 / #125


### demo-run-normal run：公開正常
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:64-132 操作別削除/投入・同一Tx・identity照合・結果属性
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：旧1method5ケースはseed/seed-existing/reset/clear-none/clear999。実装336-356は旧marketer既定値、clear以外ならseed、常にremoved属性を返す。公開正常1本は確定し旧案と一致。旧5件を必須と扱わない。
条件：seed/seed投入済み/reset/clear。ローカルDBホストかつVERCEL_ENV未設定
条件：reset/clearの削除対象は接続先に存在する明示16表。clearはUser照合の対象外
期待：identity照合後に全体確定、操作別DemoResult属性。Fakeへの削除・投入・確定委譲を確認
旧予定：#126
変更：DB/Session/identity/保存をFakeとし操作別公開結果・UserID・一括確定順を1正常methodで確認する追加候補
変更：旧5条件の採用/組合せを確認。接続先に存在する明示16表を対象とし旧Snapshot/Checkpoint/exa表を必須へ追加しない
変更：実DBのTRUNCATEや採番復元を単体の証明として扱わない
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。正常の具体ケース集合とFake境界は未承認。必要1本は確定。旧5ケースを自動採用せず、編集承認前に具体化する

### demo-run-value-error run：ValueError
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:138-144 入力・状態不正。同一物理例外型の7条件行
規則：Backend §14.2：同じ公開関数・同じValueErrorは1本
単位：Backend：1本
差分：旧active127は13ケース。old128-external-host/missing-host/vercel-previewの3ケースを既に内包し、changes127/128統合を確認。128はtests配列に独立存在しない。物理型による1本は確定し旧案と一致。旧bool/float/string/hostなし等の具体値を必須とはしない。
条件：不正操作
条件：seed/resetのID欠落
条件：seed/resetのIDが正整数以外
条件：非ローカルDBホスト
条件：VERCEL_ENV設定済み
条件：対象User不存在
条件：対象Userがregistered以外
期待：ValueError。入力/環境不備はDB変更なし、開始済みの操作はrollbackと終了。正常commitなし
旧予定：#127 / #128
変更：ValueErrorの1methodを追加候補とし7設計条件を対応づける。旧128を独立復活させない
変更：旧13条件の具体値・型・組合せの採用を確認。開始前/後の不備を区別してFakeのcommit/rollback/終了期待を確定する
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。正整数制約の具体値・環境値・登録状態のケース集合とFakeは未承認。必要1本の公開仕様は確定。追加候補であり旧13ケースの承認や編集実施を意味しない

### demo-run-db-error run：SQLAlchemyError
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:107-114,145 照合/削除/投入/確定のDB操作失敗
規則：Backend §14.2：SQLAlchemyError型の1本。失敗箇所でmethodを分割しない
単位：Backend：1本
差分：旧1method2ケースはseed-partial/reset-clear-and-partial。設計は照合/確定も含み、旧2ケースだけを必須集合/完全網羅とは扱えない。engine.beginとSession savepointの境界に注意。物理型による1本は確定し旧案と一致。
条件：DBの照合・削除・投入・確定でエラー
期待：元SQLAlchemyErrorを伝播。開始済み操作はrollback/終了。成功確定なし
旧予定：#129
変更：同一SQLAlchemyError EをFakeから注入し同一例外伝播・開始済みTx取消委譲・終了を1methodで確認する追加候補
変更：操作/失敗段階の採用を確認して具体名・Fakeを確定。実DBの別Tx復元テストへ拡張しない
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。失敗注入段階・具体名・Fakeは未承認。必要1本は確定。旧2ケースから代表段階を独断選択せず、編集承認前に具体化する

### demo-run-identity-error run：RuntimeError
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:101-114,146 identity指紋不一致で全体取消
規則：Backend §14.2：RuntimeError型の1本
単位：Backend：1本
差分：旧1method1ケースはreset。指紋不一致と物理例外型による1本は確定し旧案と一致。設計はseed/reset/clear共通なので旧resetの代表採用は未承認。実装352-353に不一致判定あり。
条件：会社・認証情報の変更前後の指紋が不一致
期待：指定RuntimeError、rollback/終了、成功commitなし
旧予定：#130
変更：前後指紋を異なる値にしたFakeで1RuntimeError methodを追加する候補
変更：操作・具体指紋fixtureを確認し旧resetの採否を決める。identity保全の実DB全行復元を単体へ追加しない
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。必要1本と不一致条件は確定し、具体操作・指紋fixture・名前の選択は未承認。候補表示であり編集承認・実施済みではない

### demo-seed-normal seed_demo：公開正常
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:148-179 registeredのUser所有12会話・本人重複抑止・Role非依存
規則：Backend §14.2：公開関数正常1本
単位：Backend：1本
差分：旧1method2ケースcreate/existingはRoleなしUser21・他人22履歴。実装263-333はMarketer/User.status=active照合、Session.marketer_id、作成時だけmarketer_idを返す。公開正常1本は確定し旧案と一致。旧2件でRole状態をすべて必須ケース化したとは扱わない。
条件：正のUserID、既存Userがregistered。Roleなし/保有/無効いずれも正常
条件：本人のPrototypeデモ通常会話が投入済みかで作成/省略。他人の投入済みだけでは省略しない
期待：新規は12会話と関連実行記録を当該User所有で保存。created/user_idとsessionsまたはmessage。自身でcommitせずrunへ委ねる
旧予定：#131
変更：保存依存をFake化しUser所有12会話・本人重複抑止・公開結果・自身のcommitなしを1正常methodで確認する追加候補
変更：Role/他人履歴/作成省略の入力集合を合意後、旧create/existingの採用を決める。DemoWriter内部methodの個別テストは増設しない
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。必要1本と保証内容は確定。Role状態・履歴有無の具体ケース集合、保存Fake境界、名前は未承認。追加候補を完全なケース承認と扱わない

### demo-seed-value-error seed_demo：ValueError
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:155-157,185-187 正整数不備/不存在/registered以外
規則：Backend §14.2：ValueError型の1本
単位：Backend：1本
差分：旧1method4ケースは0/999/invited/suspended。設計3条件行をmethod3本/4本へ分割しない。物理型による1本は確定し旧案と一致。ID0/不存在999は旧具体値であり正整数不備の全パラメータ集合は未承認。
条件：UserIDが正の整数以外
条件：対象User不存在
条件：対象Userがregistered以外。invited/suspendedは拒否
期待：ValueError。保存委譲・自身のcommitなし。全体取消は呼出元へ
旧予定：#132
変更：3条件をValueError1methodの追加候補へ対応づけ、Role有無だけでは拒否しない準備にする
変更：旧0/999/invited/suspendedの採用と具体入力を確認後に名前・ケースを確定。実DBのrollback結果をここで検証しない
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。必要1本は確定。具体値・ケース集合・fixture・名前は未承認。追加候補は編集承認や作成実施済みを意味しない

### demo-seed-db-error seed_demo：SQLAlchemyError
予定：追加
根拠：docs/specs/modules/DEMO_DATASET.md:163-172,188 対象/重複照合/会話保存のDB失敗
規則：Backend §14.2：SQLAlchemyError型の1本
単位：Backend：1本
差分：旧1method3ケースuser-read/duplicate-read/partial-saveは設計条件に対応。物理型による1本は確定し旧案と一致。実装用Fakeと保存失敗の具体段階は未承認。既存テスト/fixtureなし。
条件：対象User照合
条件：投入済み会話照合
条件：会話保存
期待：元SQLAlchemyErrorをそのまま伝播。自身のcommitなし、操作全体のrollbackは呼出元へ
旧予定：#133
変更：同じ物理例外型の1methodを追加候補とし、旧3失敗箇所の具体注入点を合意する
変更：元例外の同一性とcommitしない境界を確認。runの全体rollbackをseed_demoへ要求しない
編集先：backend/tests/unit/scripts/test_demo_dataset.py
未確定：作成準備未完了。必要1本と失敗条件は確定。Fake・具体失敗注入点・名前は未承認。追加候補を編集承認や完全なケース承認と扱わない

## 分類判断待ち
旧 #12 / 旧 #13 / 旧 #14: IdentityRepository.create_company_with_responsibleは企業・最初の責任者登録。ログイン業務へ無理に混在させない。旧active11は現plan.jsonに存在しない。 / 初期企業/責任者登録を6バッチのどこへ分類するか確認。根拠はdocs/specs/modules/IDENTITY_REPOSITORY.md:165–221。正常1本＋IntegrityError1本＋SQLAlchemyError1本の3単位は維持できるが、今回ログインの本数へ加算しない。
: IdentityRepository.email_existsは全企業メール重複照会で、本人認証のfind_login_target/get_auth_userとは別責務。 / docs/specs/modules/IDENTITY_REPOSITORY.md:133–163の正常1本/SQLAlchemyError1本は初期登録・招待側の分類判断待ち。ログインの不足として自動追加しない。
