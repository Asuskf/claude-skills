# Fuentes leídas

Todas leídas completas (versión `.md` en docs.aws.amazon.com). Ninguna página contenía instrucciones dirigidas al
lector automático.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-best-practices.html | Security best practices for your VPC | Multi-AZ, SG, NACL, Flow Logs, Network Access Analyzer, GuardDuty | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html | NAT gateways | NAT pública vs privada, consideraciones | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html | NAT gateway basics | Una por AZ, ancho de banda, pps, 55 000 conexiones, sin SG, puertos 1024-65535 | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html | Pricing for NAT gateways | Cobro por hora y GB; misma AZ o una por AZ; endpoints para ahorrar | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html | Regional NAT gateways for automatic multi-AZ expansion | Sin subred pública, expansión hasta 60 min, 32 IP por AZ, sin NAT privada | 2026-11-20 |
| https://aws.amazon.com/vpc/pricing/ | Amazon VPC Pricing | NAT 0,045 USD/h y /GB (US East Ohio), NAT regional por AZ, IPv4 0,005 USD/h | 2026-11-20 |
| https://aws.amazon.com/privatelink/pricing/ | AWS PrivateLink pricing | 0,01 USD/h por ENI (ejemplo us-east-1), 0,01 USD/GB primer PB | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html | Gateway endpoints | Sin costo, rutas con prefix list, prefijo más largo, regla de SG a prefix list | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html | Gateway endpoints for Amazon S3 | Consideraciones, aws:SourceIp no sirve, 20 por región / 255 por VPC, políticas de ejemplo | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-ddb.html | Gateway endpoints for Amazon DynamoDB | Solo IPv4, corte de conexiones al crear, políticas de ejemplo | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html | Access AWS services through AWS PrivateLink | DNS privado, 2 AZ recomendado, cobro por hora por AZ | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html | Control access to VPC endpoints using endpoint policies | Política por defecto total, no reemplaza IAM, Principal `*` en gateway, 20 480 caracteres | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html | Control traffic to your AWS resources using security groups | Stateful, qué no filtran, buenas prácticas | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html | Security group rules | Egreso por defecto, referencia a SG, peso de prefix lists | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/default-security-group.html | Default security groups for your VPCs | Reglas por defecto, no borrable, no usarlo | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html | Control subnet traffic with network access control lists | Stateless, orden de reglas, límites | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html | Logging IP traffic using VPC Flow Logs | Destinos, sin impacto, cobro como vended logs | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/security-vpc-bpa.html | Block public access to VPCs and subnets | Modos bidirectional e ingress-only, exclusiones | 2026-11-20 |
| https://docs.aws.amazon.com/vpc/latest/userguide/security-vpc-bpa-basics.html | VPC BPA basics | Qué bloquea (IGW, NAT, ALB/NLB), qué no, 50 exclusiones por cuenta y región, Organizations | 2026-11-20; releída 2026-11-21 |
| https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html | Amazon VPC quotas | Cuotas de VPC, EIP, NAT, SG, NACL, ENI, rutas | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html | Giving Lambda Event Functions access to resources in an Amazon VPC | Hyperplane ENI, 65 000 conexiones, 14 días Inactive, 20 min, permisos, Deny por SourceFunctionArn, claves de condición | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html | Enable internet access for VPC-connected Lambda Event Functions | Subred privada + NAT, 2 AZ, NAT por AZ, subred pública no da internet | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-endpoints.html | Connecting inbound interface VPC endpoints for Lambda | Endpoint de la API de Lambda, DNS privado, `use1-az3` limitada | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html | Use Secrets Manager secrets in Lambda Event Functions | Extensión: puerto 2773, caché 300 s, variables de entorno, rotación | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/vpc-endpoint-overview.html | Using an AWS Secrets Manager VPC endpoint | Endpoint de interfaz, DNS privado, política de ejemplo | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html | Use AWS Secrets Manager secrets in AWS Lambda functions | Lambda en VPC necesita endpoint para la extensión | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html | Secret encryption and decryption in AWS Secrets Manager | Secrets Manager llama a KMS Decrypt en nombre del llamante; kms:ViaService | 2026-11-20 |

## Revisión 2026-11-21

Releídas para contrastar cifras: `vpc/pricing`, `privatelink/pricing`, `amazon-vpc-limits`, `nat-gateway-basics`,
`nat-gateways-regional`, `configuration-vpc` (Lambda) y `with-secrets-manager` (Lambda). Coinciden con la skill salvo
lo corregido (exclusiones de BPA). Páginas nuevas:

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-limits-endpoints.html | AWS PrivateLink quotas | 50 interfaz por VPC, 20 gateway por región / 255 por VPC, política 20 480, 10→100 Gbps por AZ | 2026-11-21 |
| https://aws.amazon.com/cloudwatch/pricing/ | Amazon CloudWatch Pricing | Vended logs 0,50 USD/GB primeros 10 TB a CloudWatch Logs (us-east-1); tabla de S3 no leída completa | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/security_group | aws_security_group (proveedor 6.73.0) | Terraform quita la salida "allow all" por defecto; reglas sueltas como práctica actual; no mezclar con reglas en línea | 2026-11-21 |

La página del registry se leyó por su API (`/v2/provider-docs/<id>`), porque la web se arma con JavaScript.

## Refinamiento 2026-11-28

Releídas: `configuration-vpc` (Lambda; sin cambios en 65 000 conexiones, 14 días, 20 min, Deny por
`SourceFunctionArn`; no dice nada de CloudWatch Logs), `vpc/pricing` (solo ejemplos de US East Ohio) y
`cloudwatch/pricing` (la tabla de vended logs no se lee en HTML). Por eso los precios de us-east-1 salen de la
Price List API. Ninguna página traía instrucciones dirigidas al lector automático.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/us-east-1/index.csv | Price List API, AmazonEC2 us-east-1 | `NatGateway-Hours` 0,045 USD/h, `NatGateway-Bytes` 0,045 USD/GB, `USE1-RegionalNatGateway-Hours` 0,045 USD/h por AZ (vigentes 2026-11-01) | 2026-11-28 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonVPC/current/us-east-1/index.json | Price List API, AmazonVPC us-east-1 | Endpoint de interfaz 0,01 USD/h y 0,01 USD/GB hasta 1 PB; IPv4 pública 0,005 USD/h (publicada 2026-11-25) | 2026-11-28 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/us-east-1/index.json | Price List API, AmazonCloudWatch us-east-1 | Vended logs: CloudWatch 0,50 (IA 0,25), S3 0,25, Firehose 0,25 USD/GB los primeros 10 TB; Parquet 0,03 USD/GB | 2026-11-28 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/ec2-controls.html | Security Hub controls for Amazon EC2 | EC2.2 (High) y EC2.6 (Medium): títulos y severidad | 2026-11-28 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html | AWS Foundational Security Best Practices standard | FSBP incluye EC2.2, EC2.6, EC2.172 (VPC BPA) y Lambda.5 | 2026-11-28 |
| https://docs.aws.amazon.com/cognito/latest/developerguide/vpc-interface-endpoints.html | Access Amazon Cognito using an interface endpoint | Pool con dominio incompatible con PrivateLink; endpoints de dominio y login gestionado nunca por VPC; `CreateUserPoolDomain` bloqueado en el endpoint | 2026-11-28 |
| https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html | Lambda quotas | ENI por VPC 3 000, compartido con otros servicios (coincide con `aws-lambda`) | 2026-11-28 |
| https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/nat_gateway | aws_nat_gateway (6.74.0) | `availability_mode` (`zonal` por defecto, `regional`), `vpc_id`, `availability_zone_address`, `route_table_id` | 2026-11-28 |
| https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/flow_log | aws_flow_log (6.74.0) | `traffic_type`, `log_destination_type` (default CloudWatch), `max_aggregation_interval` 600 s, ejemplo S3 sin rol | 2026-11-28 |
| https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/default_security_group | aws_default_security_group (6.74.0) | Al gestionarlo borra todas las reglas; quitarlo del código no las restaura | 2026-11-28 |
| https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/vpc_endpoint | aws_vpc_endpoint (6.74.0) | `prefix_list_id` en endpoints `Gateway`; existe `aws_vpc_endpoint_policy` aparte | 2026-11-28 |
