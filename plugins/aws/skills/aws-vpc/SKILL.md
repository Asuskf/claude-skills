---
name: aws-vpc
description: Especialista en redes de AWS (Amazon VPC y PrivateLink) para cargas serverless. Úsala al revisar o cambiar un módulo de red (VPC de 2 AZ, subredes, rutas, internet gateway, NAT opcional, endpoints gateway de S3 y DynamoDB, endpoints de interfaz como Secrets Manager, security groups de Lambda, base de datos y endpoints), el vpc_config de una Lambda o el subnet group de Aurora, y al decidir si una salida nueva (Cognito con dominio, embed token de Power BI, gateway hacia Aurora) pide NAT o endpoint. Se dispara con "revisa la red", "la Lambda da timeout en la VPC", "hace falta NAT", "cuánto cuesta la NAT", "NAT regional", "agrega un endpoint", "endpoint de interfaz o gateway", "política del endpoint", "la Lambda no llega a Secrets Manager", "Cognito desde la VPC", "salida a internet de la Lambda", "security group de Aurora", "cierra el egreso", "abre el puerto", "Flow Logs", "Block Public Access de VPC", "EC2.2", "EC2.6", "NACL", "la Lambda quedó Inactive", "ENI de Lambda".
---

# Amazon VPC

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-vpc.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle, porqués y fuentes: [references/practicas.md](references/practicas.md), por número de sección (léelo antes de
cerrar una brecha o encender la NAT). Páginas leídas: [references/fuentes.md](references/fuentes.md). Escrita el
2026-11-20, revisada el 2026-11-21, refinada contra fuentes el 2026-11-28.

Vecinas: Init, timeouts y extensión de secretos de la Lambda en `aws-lambda`; nombre, rotación y lectura de los
secretos en `aws-secrets-manager`; `kms:Decrypt` y roles en `aws-iam-kms-secrets`; pool y TLS de Aurora en
`aws-aurora-serverless`; Flow Logs dentro de GuardDuty y controles de Security Hub en `aws-deteccion`; gateway de
Power BI hacia Aurora en `power-bi`; login gestionado de Cognito en `aws-cognito`.

## Patrón recomendado

Para una Lambda que habla con Aurora y Secrets Manager, sin salida a internet:

| Pieza | Valor | Por qué |
|---|---|---|
| VPC | DNS support y hostnames activos | Los endpoints con DNS privado los necesitan |
| Subredes privadas | 2 (una por AZ), con espacio para ENI de Lambda y Aurora | Lambda y base de datos |
| Subredes públicas + IGW | Solo si hay NAT zonal; con NAT regional no hacen falta | Superficie mínima (§11) |
| NAT | Apagada por interruptor; si se enciende, regional o una zonal por AZ | Ahorro; solo con una salida a internet escrita (§10) |
| Endpoints gateway | S3 y DynamoDB en la tabla privada, con política | Gratis (§4) |
| Endpoint de interfaz | Secrets Manager, DNS privado, 2 subredes, política propia | La extensión de secretos llega sin NAT (§5-§6) |
| SG de la Lambda | Egreso solo a SG de la base, SG de endpoints y prefix lists que use | Mínimo privilegio (§7) |
| SG de la base | Ingreso del puerto de la base solo desde el SG de la Lambda; sin egreso | Base solo desde la app |
| SG de endpoints | Ingreso 443 solo desde el SG cliente; sin egreso | Solo la app usa el endpoint |

Las Lambdas que solo llaman APIs de AWS (autorizadores, consumidores SQS) van fuera de la VPC. Mantén escrita
la tabla de salidas de cada función en VPC (§3) y decide el camino de cada salida nueva antes de programarla (§3b).

## Buenas prácticas

1. **Subredes en al menos 2 AZ.** Alta disponibilidad (también Security Hub Lambda.5).
   (fuente: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-best-practices.html)
2. **Lambda en subredes privadas.** Una subred pública no da internet ni IP pública a la función.
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html)
3. **Gateway endpoints para S3 y DynamoDB.** Sin costo; evitan NAT para esos servicios.
   (fuente: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
4. **Interface endpoint con DNS privado y en ≥ 2 AZ** para lo que no tiene gateway (Secrets Manager). El SDK y la
   extensión usan el nombre público sin cambios.
   (fuente: https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html)
5. **Lambda en VPC necesita endpoint de Secrets Manager (o NAT) para la extensión.**
   (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html)
6. **Política de endpoint restrictiva.** La de por defecto permite todo a todos. Se suma a IAM, no lo reemplaza.
   (fuente: https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html)
7. **SG con mínimo privilegio que referencian SG, no CIDR.** Sin rangos grandes de puertos.
   (fuente: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
8. **Egreso del SG de la Lambda acotado**: puerto de la base al SG de la base, 443 al SG de endpoints y, si se usa
   S3, 443 a su prefix list. (fuente: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
9. **SG por defecto sin reglas y sin uso.** Por defecto permite todo entre miembros y todo el egreso; Security Hub
   EC2.2 (High, en FSBP) lo marca. (fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/ec2-controls.html)
10. **NACL por defecto basta**; NACL propia solo como capa extra (es stateless).
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html)
11. **Flow Logs en cada VPC real**, al menos `REJECT`, para diagnosticar SG. Sin impacto en latencia. EC2.6 (FSBP).
    (fuente: https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)
12. **Si se enciende NAT: NAT regional, o una zonal por AZ con una tabla privada por AZ.** Una sola NAT zonal deja
    sin salida a la otra AZ si la suya cae y suma tráfico entre AZ.
    (fuente: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)
13. **NAT regional**: `availability_mode = "regional"` + `vpc_id`, sin subred pública ni `allocation_id`; se expande
    sola a las AZ con ENI (hasta 60 min).
    (fuente: https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)
14. **Denegar EC2 al código de la Lambda** con `lambda:SourceFunctionArn`: el código hereda los permisos de ENI.
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html)
15. **Block Public Access de VPC** por cuenta y región: `bidirectional` sin NAT, `ingress-only` con NAT. EC2.172 (FSBP).
    (fuente: https://docs.aws.amazon.com/vpc/latest/userguide/security-vpc-bpa.html)
16. **Cada salida nueva de una Lambda en VPC decide antes su camino** (endpoint si el servicio lo admite; si no, NAT)
    y se escribe como decisión. Un pool de Cognito con dominio no pasa por PrivateLink.
    (fuente: https://docs.aws.amazon.com/cognito/latest/developerguide/vpc-interface-endpoints.html)

## Cuotas, límites y costos

Precios de us-east-1 de la Price List API (vigentes desde 2026-11-01). Mes = 730 h.

| Concepto | Valor | Fuente |
|---|---|---|
| NAT zonal | 0,045 USD/h + 0,045 USD/GB ≈ 32,85 USD/mes fijos por NAT | Price List API (AmazonEC2) |
| NAT regional | 0,045 USD/h **por AZ** + 0,045 USD/GB ≈ 65,7 USD/mes en 2 AZ | Price List API, vpc/pricing |
| IPv4 pública (EIP de la NAT) | 0,005 USD/h ≈ 3,65 USD/mes cada una | Price List API (AmazonVPC) |
| Interface endpoint | 0,01 USD/h por AZ ≈ 7,3 USD/mes por AZ (≈ 14,6 en 2); 0,01 USD/GB el primer PB | Price List API (AmazonVPC) |
| Gateway endpoint | Gratis; 20 por región (ajustable), 255 por VPC | vpc-limits-endpoints |
| Interface endpoint: cuota y ancho | 50 por VPC (ajustable); 10 Gbps por AZ, escala a 100 Gbps | vpc-limits-endpoints |
| NAT: ancho y conexiones | 5 Gbps, escala a 100 Gbps; 55 000 conexiones por IP y destino | nat-gateway-basics |
| NAT por AZ / EIP por región | 5 / 5 | amazon-vpc-limits |
| Reglas por SG | 60 entrada + 60 salida; 5 SG por ENI | amazon-vpc-limits |
| Reglas por NACL | 20 (hasta 40) | amazon-vpc-limits |
| Hyperplane ENI de Lambda | 65 000 conexiones por ENI | configuration-vpc |
| Lambda inactiva | 14 días sin uso → `Inactive`; la siguiente invocación falla | configuration-vpc |
| Quitar VPC de una Lambda | hasta 20 min para borrar la ENI | configuration-vpc |
| Flow Logs (vended logs) | CloudWatch Logs 0,50 USD/GB (Infrequent Access 0,25); S3 0,25 USD/GB, + 0,03 si Parquet; primeros 10 TB | Price List API (AmazonCloudWatch) |
| VPC BPA: exclusiones | 50 por cuenta y región (ajustable) | amazon-vpc-limits |

Comparación (§10): salida a internet con alta disponibilidad ≈ 73 USD/mes fijos (NAT regional en 2 AZ con 2 IPv4, o 2
NAT zonales con 2 EIP), frente a ≈ 14,6 del endpoint de Secrets Manager.

## Antipatrones y errores frecuentes

| No hagas | Haz en su lugar |
|---|---|
| Lambda en subred pública esperando internet (timeout) | Subred privada + endpoint, o NAT |
| Encender NAT "por si acaso" (≈ 36,5 USD/mes con su EIP, + GB) | Endpoint por servicio AWS; NAT solo con una salida a internet decidida por escrito |
| Una NAT zonal para dos AZ (punto único de falla, cargo entre AZ) | NAT regional, o una por AZ con su tabla privada |
| Borrar el rol de ejecución antes de quitar la VPC de la Lambda (ENI huérfana) | Quitar `vpc_config`, esperar hasta 20 min y luego borrar el rol |
| `aws:SourceIp` en políticas de S3 con tráfico por endpoint | `aws:SourceVpce`, `aws:SourceVpc` o `aws:VpcSourceIp` |
| Filtrar DNS del Resolver con SG o NACL (no lo filtran) | Route 53 Resolver DNS Firewall |
| Crear o cambiar un gateway endpoint con tareas críticas en curso (corta TCP) | Hacerlo en una ventana sin tráfico |
| Diseñar contando con que la ENI persista | Tolerar `Pending`/`Inactive`: reintento y alarma |
| Creer que el endpoint con política por defecto restringe algo | Política propia con principal y recursos |
| Esperar que un SG de Terraform tenga la salida "allow all" de AWS | Declarar cada salida con `aws_vpc_security_group_egress_rule` |
| Cerrar el egreso del SG de la Lambda sin la prefix list de S3 cuando el rol ya lee S3 | Añadir 443 a la prefix list de S3 (o quitar el permiso si no se usa) |
| Poner un endpoint `cognito-idp` para un pool con dominio | No sirve. NAT, o que valide el autorizador JWT de API Gateway |

## Checklist de revisión

- [ ] Subredes nuevas en ambas AZ y sin solapar los `cidrsubnet(...)` existentes.
- [ ] Toda Lambda en VPC usa las subredes privadas y un SG propio.
- [ ] Cada salida nueva de una Lambda en VPC tiene endpoint o una NAT justificada por escrito (tabla de salidas al día).
- [ ] Endpoints de interfaz con `private_dns_enabled = true`, 2 subredes y SG con 443 solo desde SG cliente.
- [ ] Cada `aws_vpc_endpoint` tiene `policy`.
- [ ] Ninguna regla de entrada con `cidr_ipv4 = "0.0.0.0/0"`; las de SG usan `referenced_security_group_id`.
- [ ] Con NAT encendida: NAT regional, o una zonal y una tabla privada por AZ.
- [ ] Existe `aws_default_security_group` sin bloques `ingress`/`egress` (EC2.2).
- [ ] Existe `aws_flow_log` con `traffic_type` y destino con retención (EC2.6), al menos en entornos reales.
- [ ] Los comentarios de costo del módulo coinciden con la tabla de arriba.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.
