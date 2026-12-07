# ドキュメント一覧

このディレクトリには、agentic-rules のリポジトリ設計と、各ルールスキルの仕様を置く。

## spec/

人が承認した仕様を置く。

### リポジトリ設計

- [spec/repository-design.md](spec/repository-design.md) — リポジトリ全体の設計(目的、配布と更新、命名、自己完結の原則、AGENTS.md と PROJECT.md、スキルの一覧)。正本

### スキルの仕様

1 つのスキル全体の仕様。

- [spec/ci-rule.md](spec/ci-rule.md) — ba0918-ci
- [spec/documents-rule.md](spec/documents-rule.md) — ba0918-documents
- [spec/gui-structure-rule.md](spec/gui-structure-rule.md) — ba0918-gui-structure
- [spec/readability-rule.md](spec/readability-rule.md) — ba0918-readability
- [spec/reuse-rule.md](spec/reuse-rule.md) — ba0918-reuse
- [spec/rust-rule.md](spec/rust-rule.md) — ba0918-rust
- [spec/skill-authoring-rule.md](spec/skill-authoring-rule.md) — ba0918-skill-authoring
- [spec/testing-rule.md](spec/testing-rule.md) — ba0918-testing
- [spec/worktree-rule.md](spec/worktree-rule.md) — ba0918-worktree

### 規則の追記の仕様

既存のスキルの一部分だけを扱う仕様。規則を足したときの追記と、スキルの一部分の詳細仕様がある。

- [spec/excess-verification-rule.md](spec/excess-verification-rule.md) — ba0918-verification への追記(検証の過剰)
- [spec/local-environment-rule.md](spec/local-environment-rule.md) — ba0918-secrets への追記(実行環境)
- [spec/mutation-testing-rule.md](spec/mutation-testing-rule.md) — ba0918-testing の変異テストの部分
- [spec/proportionality-rule.md](spec/proportionality-rule.md) — ba0918-design への追記(継ぎ目)
- [spec/replaceability-rule.md](spec/replaceability-rule.md) — ba0918-design / ba0918-reuse への追記(置換可能性)

### 個別の仕様ファイルがないスキル

初期からあるスキルのうち、ba0918-design、ba0918-placement、ba0918-commit、ba0918-secrets、
ba0918-scaffold、ba0918-release、ba0918-delegation、ba0918-verification、ba0918-diff-review は、
範囲を [spec/repository-design.md](spec/repository-design.md) の「初期スキル」の表に記録している。
追記した規則は、上の追記の仕様にある。
