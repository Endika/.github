# Changelog

## [1.8.1](https://github.com/Endika/.github/compare/v1.8.0...v1.8.1) (2026-12-22)


### Workflows

* **web-ci:** drop the repositories' own mutation target script ([804dbea](https://github.com/Endika/.github/commit/804dbeab64a20ee34be4d7b379554a815068e1dc))

## [1.8.0](https://github.com/Endika/.github/compare/v1.7.0...v1.8.0) (2026-12-22)


### Features

* **web-ci:** apply the mutation rule to JavaScript and scripts too ([af624cd](https://github.com/Endika/.github/commit/af624cd8fa874960e00e6436b48df2b5c0d95379))

## [1.7.0](https://github.com/Endika/.github/compare/v1.6.0...v1.7.0) (2026-12-22)


### Features

* **web-ci:** choose the files to mutate with one shared rule ([b92ffba](https://github.com/Endika/.github/commit/b92ffba0071e6c42c0bbad71b3f5e48e21538f9d))

## [1.6.0](https://github.com/Endika/.github/compare/v1.5.0...v1.6.0) (2026-12-11)


### Features

* **web-ci:** reuse mutation results across runs of a pull request ([7e18213](https://github.com/Endika/.github/commit/7e18213455ef53284a2f74e6e65617cf649c42ec))

## [1.5.0](https://github.com/Endika/.github/compare/v1.4.0...v1.5.0) (2026-12-06)


### Features

* **codeql:** build Flipper apps with ufbt so the analysis sees the SDK ([41b181c](https://github.com/Endika/.github/commit/41b181c7761244a376f264fe97bfc847daf8862e))

## [1.4.0](https://github.com/Endika/.github/compare/v1.3.0...v1.4.0) (2026-12-05)


### Features

* **web-ci:** let a repository with nothing to build skip the build ([d06cb73](https://github.com/Endika/.github/commit/d06cb7360dc0aaacaaf50af73d76b367dc6e258e))

## [1.3.0](https://github.com/Endika/.github/compare/v1.2.7...v1.3.0) (2026-12-05)


### Features

* mutate only what a Python pull request touches, across shards ([0d8164a](https://github.com/Endika/.github/commit/0d8164aa38376346cb95ead8b84094dfec89e2b4))

## [1.2.7](https://github.com/Endika/.github/compare/v1.2.6...v1.2.7) (2026-12-04)


### Workflows

* add the shared Python CI workflow and expose the released version ([83bd4ba](https://github.com/Endika/.github/commit/83bd4bac46a7c2f386b3318e6c3d5af9c2c43191))
* let each Python repository pick the version its checks run on ([2c4381d](https://github.com/Endika/.github/commit/2c4381d2ea37548afd0733cdc6c6d4d69752479a))

## [1.2.6](https://github.com/Endika/.github/compare/v1.2.5...v1.2.6) (2026-12-04)


### Workflows

* fail the Flipper build when no .fap comes out and log its firmware API ([f7f889c](https://github.com/Endika/.github/commit/f7f889cc680b22caa3da59c35c8cba9bf99d62d8))

## [1.2.5](https://github.com/Endika/.github/compare/v1.2.4...v1.2.5) (2026-12-04)


### Workflows

* add the shared Flipper CI and app release workflows ([e72a587](https://github.com/Endika/.github/commit/e72a58726d52316987b3b43e2dfb4ee49e1032eb))

## [1.2.4](https://github.com/Endika/.github/compare/v1.2.3...v1.2.4) (2026-12-03)


### Workflows

* run commitlint and a gitleaks scan in every web repository ([a9a68d1](https://github.com/Endika/.github/commit/a9a68d1d96fcc7b38573d7ab886f04fdc314f8bd))

## [1.2.3](https://github.com/Endika/.github/compare/v1.2.2...v1.2.3) (2026-12-03)


### Workflows

* run knip in every web repository ([cc2705c](https://github.com/Endika/.github/commit/cc2705c68d710893ad19979f554c4b653fec125d))

## [1.2.2](https://github.com/Endika/.github/compare/v1.2.1...v1.2.2) (2026-12-03)


### Workflows

* make secret-scan and commitlint explicit inputs ([4c630b4](https://github.com/Endika/.github/commit/4c630b407fc780d1b57fd7bcd62607274af2eacc))

## [1.2.1](https://github.com/Endika/.github/compare/v1.2.0...v1.2.1) (2026-12-03)


### Workflows

* run test:coverage in web CI without checking that the script exists ([51e9d3c](https://github.com/Endika/.github/commit/51e9d3cd09094cd25927da5f0475fa5bda136414))

## [1.2.0](https://github.com/Endika/.github/compare/v1.1.0...v1.2.0) (2026-12-03)


### Features

* run test:coverage and knip in web CI when the repository has them ([7b82a9e](https://github.com/Endika/.github/commit/7b82a9e6eb874b289f121ae3be36ad376c935345))

## [1.1.0](https://github.com/Endika/.github/compare/v1.0.0...v1.1.0) (2026-12-03)


### Features

* run the repository's secret scan in web CI when it has one ([730059b](https://github.com/Endika/.github/commit/730059b9bd283a76869974209275092bd49df596))

## 1.0.0 (2026-12-03)


### Workflows

* add the reusable workflows the web repositories share, released at v1 ([521769b](https://github.com/Endika/.github/commit/521769b7b1ee65ccaa9079b1886447195caa5557))
* release workflow changes, since they are what the repositories consume ([79c90f3](https://github.com/Endika/.github/commit/79c90f349a35812d15935f302060c897e18a3305))
