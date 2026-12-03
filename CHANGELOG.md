# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Los plugins no fijan versión: cada
commit en `main` se publica. Aquí se anotan los cambios que alguien que usa las skills debería conocer.

## [Sin publicar]

## 2026-12-02: primera publicación

### Agregado
- Marketplace `asuskf-skills` con 5 plugins y 28 skills:
  - `aws` (17)
  - `terraform` (2)
  - `datos-microsoft` (4)
  - `trabajo-con-agentes` (3)
  - `git-github` (2)
- Patrón de contexto de proyecto: cada skill lee `docs/skills/<skill>.md` del repo en el que se usa.
- Documentación por plugin y por skill (`README.md` generado), plantillas y guía de contribución.
- CI: `scripts/validar.py`, `claude plugin validate` y gitleaks.
