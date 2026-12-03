# Seguridad

Este repo solo contiene texto y scripts de validación: no maneja credenciales ni datos de usuarios. Aun así, una skill
puede recomendar algo inseguro o quedar desactualizada frente a un cambio del proveedor.

## Reportar un problema

- **Una recomendación insegura** (por ejemplo, una política IAM demasiado amplia o un consejo que expone datos): abre
  un [aviso privado de seguridad](https://github.com/Asuskf/claude-skills/security/advisories/new). No abras un issue
  público.
- **Un secreto publicado por error** en un commit: repórtalo igual por aviso privado. Se rota primero y después se
  limpia el historial.
- **Un dato desactualizado sin riesgo de seguridad**: usa un issue normal.

Respuesta esperada: en menos de 7 días.

## Lo que el repo hace para evitarlo

- [gitleaks](https://github.com/gitleaks/gitleaks) en cada push y PR.
- `scripts/validar.py` rechaza contenido privado de proyectos (rutas, nombres y brechas). Eso vive en el repo de cada
  proyecto ([docs/contexto-de-proyecto.md](docs/contexto-de-proyecto.md)).
- Las skills se leen como instrucciones para un agente: revisa un PR que cambie una skill con el mismo cuidado que
  código. Mira en especial los comandos que propone y los permisos que sugiere.
