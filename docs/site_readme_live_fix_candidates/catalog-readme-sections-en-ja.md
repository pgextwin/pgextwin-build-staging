# `pgextwin/catalog` README Header & Footer Fix Candidates (EN/JA)

Keep the generated `## Non-included` / `## 非収録` and included extension lists intact; replace only the surrounding header and footer blocks below.

## 1. `pgextwin/catalog` `README.md` (EN)

### Header (replace lines before `## Non-included`, removing the empty `## Local checks` heading)

```markdown
# pgextwin Catalog

> Bilingual pair: [日本語 (`README_ja.md`)](README_ja.md) | [Documentation Hub](site/en/docs/index.md) ([Catalog Site](https://pgextwin.github.io/catalog/en/))

Catalog and command-line tools for locating and verifying PostgreSQL extension archives for Windows x64. The Catalog distinguishes central builds from original packages supplied by an external provider. Use the signed Catalog to select a PostgreSQL major version and verify before installing. See the [CLI contract](tools/registry-v1/README.md) for the commands, JSON output, and exit codes.
```

### Footer (place immediately after the generated extension list, restoring the `## Local checks` heading above its body)

```markdown
## Local checks

Run `python3 tools/registry-v1/test_contract.py` for the registry/serializer checks. With the SDK selected by `global.json`, run `dotnet build dotnet/PgExtWin.slnx` and `dotnet run --project dotnet/tests/PgExtWin.Contract.Tests` for the CLI checks.

Production distribution requires an approved registry, the signed feed from the pinned repository, and a release whose output bytes and offline verification material have been independently checked. Do not publish local test data as the catalog feed.

## License

First-party Catalog software and documentation use the [PostgreSQL License](LICENSE).
See [third-party notices](THIRD-PARTY-NOTICES.md) for dependency terms. Each distributed extension retains its own license and notices.
```

## 2. `pgextwin/catalog` `README_ja.md` (JA)

### Header (replace `# pgextwin` before `## 非収録`)

```markdown
# pgextwin カタログ

> 対訳: [English (`README.md`)](README.md) | [ドキュメントハブ](site/ja/docs/index.md)（[カタログサイト](https://pgextwin.github.io/catalog/ja/)）

Windows x64 向け PostgreSQL 拡張機能アーカイブの一覧取得およびオフライン検証を行うためのカタログとコマンドラインツールです。カタログは中央ビルドと外部提供元の配布物を区別します。署名済みカタログで PostgreSQL メジャーバージョンを選択し、配置前にオフライン検証してください。コマンド仕様・JSON 出力・終了コードは [CLI 仕様（`tools/registry-v1/README.md`）](tools/registry-v1/README.md) を参照してください。
```

### Footer (replace trailing `[English](README.md)` after the generated extension list)

```markdown
## ローカル確認

レジストリおよびシリアライザの検証は `python3 tools/registry-v1/test_contract.py` を実行してください。CLI の検証は `global.json` で指定された SDK を用いて `dotnet build dotnet/PgExtWin.slnx` および `dotnet run --project dotnet/tests/PgExtWin.Contract.Tests` を実行してください。

本番配布には、承認済みレジストリ、固定リポジトリから生成された署名済みフィード、ならびに成果物バイト列とオフライン検証資材が独立確認されたリリースが必要です。ローカル検証用データをカタログフィードとして公開しないでください。

## ライセンス

`pgextwin` カタログ独自のソフトウェアおよび文書には [PostgreSQL License](LICENSE) を適用します。依存関係の条件は [第三者通知（`THIRD-PARTY-NOTICES.md`）](THIRD-PARTY-NOTICES.md) を参照してください。各配布拡張機能にはそれぞれのライセンスと通知が適用されます。
```
