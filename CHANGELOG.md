# Changelog

## [0.2.2](https://github.com/try-auroraview/auroraview-nuke/compare/auroraview-nuke-v0.2.1...auroraview-nuke-v0.2.2) (2026-12-22)


### Bug Fixes

* upload assets during release replay ([360dfb5](https://github.com/try-auroraview/auroraview-nuke/commit/360dfb55847efb92ad8dbdfdd458b1f3474f2617))
* upload assets during release replay ([50e1755](https://github.com/try-auroraview/auroraview-nuke/commit/50e1755756882b2c758930af34b45e0a3e384f2c))
* validate adapter artifacts on release runner ([cd85866](https://github.com/try-auroraview/auroraview-nuke/commit/cd8586625f623ec32fc102108ed4a9f882276f18))
* validate adapter artifacts on release runner ([bb8861d](https://github.com/try-auroraview/auroraview-nuke/commit/bb8861dfda3e1768e89e9796f306804ca483c8b1))

## [0.2.1](https://github.com/try-auroraview/auroraview-nuke/compare/auroraview-nuke-v0.2.0...auroraview-nuke-v0.2.1) (2026-12-22)


### Bug Fixes

* support replaying component releases ([ecfce29](https://github.com/try-auroraview/auroraview-nuke/commit/ecfce29f5253a58bef7276508646baaee5c8aa5d))
* trigger releases for component tags ([5a398dc](https://github.com/try-auroraview/auroraview-nuke/commit/5a398dca7faa0e40a79e97034f8d2b756c193637))
* trigger releases for component tags ([91460f7](https://github.com/try-auroraview/auroraview-nuke/commit/91460f78caa7e7dcb5a8211f013c190fd2dcd2a2))

## [0.2.0](https://github.com/try-auroraview/auroraview-nuke/compare/auroraview-nuke-v0.1.0...auroraview-nuke-v0.2.0) (2026-12-22)


### ⚠ BREAKING CHANGES

* Major architecture refactoring

### Features

* **contract:** add host-adapter and render-backend contracts ([5169694](https://github.com/try-auroraview/auroraview-nuke/commit/5169694e541d1d3b4a953f289280ba5d46bae2c3))
* extract standalone Nuke adapter package ([fad2657](https://github.com/try-auroraview/auroraview-nuke/commit/fad265789a401a8c48b366a67b9a355aedd9b663))
* initial project setup with comprehensive tests and CI/CD ([31bbc7c](https://github.com/try-auroraview/auroraview-nuke/commit/31bbc7cd6bef87a8c40696cd714cc1817970c0d3))
* refactor architecture - migrate core modules to auroraview-core crate ([0f0ec95](https://github.com/try-auroraview/auroraview-nuke/commit/0f0ec9554cff10c2cc97d46fade5202720ac9b54))
* **thread-safety:** add DCC thread-safe utilities and WebView dcc_mode support ([3859deb](https://github.com/try-auroraview/auroraview-nuke/commit/3859deb51d383e6f30e5055f5c2b3b9ef0611c4c))
* **thread-safety:** add deadlock prevention and timeout protection ([fc91e03](https://github.com/try-auroraview/auroraview-nuke/commit/fc91e03a30c5175813bafb25d3020c2a7f585899))
* **utils:** add thread dispatcher for DCC main thread execution ([bd916dd](https://github.com/try-auroraview/auroraview-nuke/commit/bd916dd5f9af8f84c32d3f9cf17185c08fc16715))


### Code Refactoring

* register Nuke through Core 0.5.22 host slots ([#3](https://github.com/try-auroraview/auroraview-nuke/issues/3)) ([7462a24](https://github.com/try-auroraview/auroraview-nuke/commit/7462a24f3f8b209a4439761a2c9bf6e8baf1f707))
* restructure architecture and consolidate platform-specific implementations ([e81c6c2](https://github.com/try-auroraview/auroraview-nuke/commit/e81c6c26de1b6d222fd3d96927bf19d93b315ce9))
* use Core package registration for Nuke ([60cd30c](https://github.com/try-auroraview/auroraview-nuke/commit/60cd30c1f3c79bdd124a6f1086ebdc192ee7870b))
* use Core package registration for Nuke ([32aa6d7](https://github.com/try-auroraview/auroraview-nuke/commit/32aa6d73596d884297399995029843d74b044fc6))


### Documentation

* **dcc:** add thread safety sections and Substance Painter integration ([79223b4](https://github.com/try-auroraview/auroraview-nuke/commit/79223b49b4902eeee9a93b25ef14ae65ce98c5ef))
