# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Los plugins no fijan versión: cada
commit en `main` se publica. Aquí se anotan los cambios que alguien que usa las skills debería conocer.

## [Sin publicar]

### Cambiado
- `buenas-practicas-claude-code`: refinada con Claude Code v2.1.331–v2.1.335. Se agregaron Claude Approvals, `/ship`,
  `/steward` y PR Steward, compartir sesiones, auto-compact cerca de 400K y endurecimiento de hooks, permisos,
  sandbox y managed settings. Claude Code in Slack pasa a Obsoletas.
- `harness-prompting`: protocolo A/B y prueba de continuidad del proyecto 02. El handoff (T6) queda alineado con la
  plantilla oficial.
- Las dos skills auto-actualizables refinan ahora con una bitácora reanudable (`references/BITACORA.md`), una
  colmena de lectores `web-fetch` en paralelo (un mensaje, máx. 5, brief completo con reglas de seguridad) y un
  juez independiente con esfuerzo alto que solo ve el diff y las fuentes.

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
