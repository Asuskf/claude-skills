# Prácticas de VPC en detalle

Cada práctica: regla, porqué y fuente. Resumen corto en `../SKILL.md`. Refinado contra la Price List API el
2026-11-28.

## 1. Diseño de subredes y AZ

- **Regla:** subredes en al menos dos AZ y recursos repartidos en ambas.
- **Porqué:** cada AZ es uno o más centros de datos aislados; repartir da alta disponibilidad y tolerancia a fallos.
  La guía de Lambda recomienda 2 AZ, 2 subredes públicas y 2 privadas como base.
- **Cuidado:** la AZ `use1-az3` tiene capacidad limitada para Lambda en VPC; no usarla en us-east-1. El orden de
  `names` cambia por cuenta, así que el ID de AZ real puede ser `use1-az3` (**POR VERIFICAR** al crear cada entorno).
  Para descartarla sin depender del orden: `exclude_zone_ids = ["use1-az3"]` en `data "aws_availability_zones"`.
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-best-practices.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-endpoints.html

## 2. Lambda dentro de la VPC

- **Regla:** conectar la función a subredes **privadas**; con más de una AZ.
- **Porqué:** al entrar en la VPC, la función solo ve recursos de esa VPC. Una subred pública no le da IP pública
  ni internet. Lambda crea una Hyperplane ENI por combinación subred + SG y la comparte entre funciones.
- **Detalles útiles:**
  - Cada Hyperplane ENI admite hasta 65 000 conexiones/puertos; Lambda escala ENI sola.
  - Crear la ENI deja la función en `Pending` varios minutos.
  - 14 días sin invocar: Lambda reclama la ENI, la función pasa a `Inactive` y la siguiente invocación falla
    hasta que vuelve a `Active`. En un entorno con poco tráfico esto puede pasar: no diseñar contando con la ENI.
  - Quitar la VPC tarda hasta 20 min en liberar la ENI. Si se borra antes el rol de ejecución, la ENI queda
    huérfana (tipo `interface`) y bloquea borrar subredes y SG; se borra a mano.
  - Reusar las mismas subredes y SG en otra función evita crear otra ENI.
- **Permisos:** `AWSLambdaVPCAccessExecutionRole` (o `ec2:CreateNetworkInterface`, `DescribeNetworkInterfaces`,
  `DescribeSubnets`, `DeleteNetworkInterface`, `AssignPrivateIpAddresses`, `UnassignPrivateIpAddresses` sobre `*`).
  El código de la función hereda esos permisos; AWS propone un Deny con la condición `lambda:SourceFunctionArn`
  para que solo el servicio los use. El Deny de ejemplo cubre esas acciones más
  `ec2:DetachNetworkInterface`.
- **Gobierno:** las claves `lambda:VpcIds`, `lambda:SubnetIds` y `lambda:SecurityGroupIds` permiten exigir VPC o
  limitar subredes y SG en `CreateFunction`/`UpdateFunctionConfiguration`.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html

## 3. Salidas de una Lambda en VPC y cómo cubrirlas

- **Regla:** tener escrita la tabla de salidas de cada función en VPC (destino, puerto, cómo llega) y revisarla en
  cada cambio de código que agregue una llamada.

| Destino | Cómo llega | Nota |
|---|---|---|
| Base de datos (p. ej. 5432) | Dentro de la VPC, SG de la Lambda → SG de la base | TLS en el pool |
| Secrets Manager 443 | Endpoint de interfaz con DNS privado | La extensión (localhost:2773) llama a Secrets Manager; en VPC necesita endpoint o NAT |
| KMS | No hace falta salida | Secrets Manager llama a KMS `Decrypt` en nombre del llamante; la Lambda solo necesita permiso `kms:Decrypt` (acotado con `kms:ViaService`) |
| S3 / DynamoDB | Endpoint gateway (§4) | El egreso del SG necesita la prefix list |
| CloudWatch Logs | No pasa por la ENI | Lo envía el servicio Lambda (**POR VERIFICAR**: `configuration-vpc` no lo dice; releída 2026-11-28) |
| Internet (Cognito con dominio, APIs fuera de AWS) | NAT | §3b |

- **Extensión de secretos:** cachea 300 s por defecto (`SECRETS_MANAGER_TTL`, máx. 300), hasta 1 000 secretos,
  puerto 2773, cabecera `X-Aws-Parameters-Secrets-Token`. Timeout de petición por defecto 0 (sin límite): fijar
  `SECRETS_MANAGER_TIMEOUT_MILLIS` y un timeout corto en el cliente, para que si el endpoint falla el síntoma sea un
  error rápido y no el timeout de la función (ver `aws-lambda`).
- **Rotación:** releer el secreto en cada conexión nueva no cambia nada en la red: cada lectura sale por el mismo
  endpoint.
- Fuentes: https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html ·
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html

## 3b. Salidas futuras: qué pide NAT

- **Regla:** antes de agregar una llamada saliente a una Lambda en VPC, mirar si el destino admite PrivateLink. Si
  no, la única vía es NAT (§10), y eso se decide por escrito con su costo.
- **Cognito:** según la guía de Cognito, un pool con dominio es incompatible con PrivateLink, y los endpoints de dominio (login gestionado, `/oauth2/token`,
  federación, código de autorización) nunca pasan por un endpoint de VPC. Consecuencias:
  - Si el servidor canjea el código o refresca tokens, necesita NAT.
  - Un endpoint `com.amazonaws.<región>.cognito-idp` no sirve mientras exista el dominio. Cognito además bloquea
    `CreateUserPoolDomain` desde el endpoint.
  - Para validar JWT sin NAT: dejar que valide el autorizador JWT de API Gateway, o
    empaquetar las claves públicas al desplegar. El endpoint `cognito-idp` sí sirve `.well-known/jwks.json`, pero solo
    si el pool no tiene dominio (guía leída el 2026-12-22). Riesgo de confiar en claims reenviados: ver `power-bi` (cabecera `x-amzn-request-context`).
- **Power BI embebido (candidato, skill `power-bi`):** la Lambda pide el token a Entra ID y a la API REST de Power
  BI. No son servicios de AWS: no hay endpoint posible, solo NAT.
- **Gateway de datos de Power BI (candidato):** una EC2 Windows en la subred privada que sale a Azure. También NAT.
  La alternativa sin NAT es VPN hacia un VNet data gateway (`power-bi`).
- **Costo:** con alta disponibilidad, ≈ 73 USD/mes fijos más 0,045 USD/GB (§10). Un SG no filtra por nombre de
  dominio: con la NAT encendida, el egreso de la Lambda a 443 queda abierto a todo internet. Limitarlo por FQDN pide
  otro servicio (p. ej. AWS Network Firewall), fuera de esta skill.
- Fuentes: https://docs.aws.amazon.com/cognito/latest/developerguide/vpc-interface-endpoints.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html

## 4. Gateway endpoints (S3 y DynamoDB)

- **Regla:** usarlos siempre que algo en la VPC hable con S3 o DynamoDB.
- **Porqué:** no tienen costo, no usan PrivateLink y evitan NAT. Añaden una ruta con la prefix list del servicio en
  las tablas asociadas; esa ruta gana a `0.0.0.0/0` por prefijo más largo.
- **Límites:** solo misma región; DynamoDB solo IPv4; no sirven desde on-premises, peering entre regiones ni
  transit gateway. 20 por región (ajustable), 255 por VPC. Una ruta por servicio por tabla.
- **SG/NACL:** el tráfico va a IP públicas del servicio; el egreso del SG debe permitir 443 a la prefix list. Una
  regla con prefix list gestionada cuenta como su "peso" en reglas.
- **Al crearlos o cambiarlos** se cortan conexiones TCP abiertas: no hacerlo con tareas críticas en curso.
- **Políticas:** con gateway endpoints, `Principal` debe ser `*` y el principal se filtra con `aws:PrincipalArn`.
  En buckets, `aws:SourceIp` no funciona con tráfico por endpoint; usar `aws:SourceVpce`, `aws:SourceVpc` o
  `aws:VpcSourceIp`.
- **Nota:** se pueden mantener aunque hoy nadie los use, porque no cuestan. Si un rol en la VPC empieza a leer S3,
  el egreso del SG necesita la prefix list (`data "aws_prefix_list"` o `aws_vpc_endpoint.<x>.prefix_list_id`).
- Fuentes: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html ·
  https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html ·
  https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-ddb.html

## 5. Interface endpoints (PrivateLink)

- **Regla:** DNS privado activado, una subred por AZ en al menos 2 AZ, SG que permita 443 solo desde los clientes.
- **Porqué:** con DNS privado, el SDK y la extensión usan el nombre público del servicio y resuelven a las IP de
  las ENI del endpoint sin tocar código. Requiere `enable_dns_support` y `enable_dns_hostnames` en la VPC. Si una
  sola AZ tiene ENI y esa AZ cae, la otra pierde el servicio.
- **Costo:** se cobra por hora por AZ y por GB. us-east-1 (Price List API, `USE1-VpcEndpoint-Hours` y `-Bytes`,
  publicada 2026-11-25): 0,01 USD/h por AZ (≈ 7,3 USD/mes por AZ; ≈ 14,6 con 2 AZ) y 0,01 USD/GB hasta 1 PB.
- **Comparación con NAT:** para servicios de AWS, el endpoint (≈ 14,6 USD/mes en 2 AZ) sale más barato que una NAT
  zonal (≈ 36,5 USD/mes con su EIP + 0,045 USD/GB). Con 5 endpoints de interfaz en 2 AZ (≈ 73) el fijo iguala al de
  una salida a internet con alta disponibilidad (§10); ahí hay que comparar caso por caso. Para destinos fuera de
  AWS no hay elección: NAT (§3b).
- Fuentes: https://docs.aws.amazon.com/vpc/latest/privatelink/privatelink-access-aws-services.html ·
  https://aws.amazon.com/privatelink/pricing/ ·
  https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonVPC/current/us-east-1/index.json ·
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/vpc-endpoint-overview.html

## 6. Políticas de endpoint

- **Regla:** adjuntar una política que limite acciones y recursos.
- **Porqué:** la política por defecto permite `*` a `*`. La política no reemplaza IAM ni políticas de recurso: se
  evalúan todas. Máximo 20 480 caracteres; tarda unos minutos en aplicar.
- **Ejemplo (Secrets Manager):** permitir solo `secretsmanager:GetSecretValue` al principal del rol que lee, sobre
  los secretos que lee (p. ej. `rds!cluster-*` y `<app>/<entorno>/interno/<componente>/*`).
  - Trampa de dependencias: si el módulo de red se crea antes que la base y la API, no conoce esos ARN. Opciones:
    patrones de ARN armados con cuenta, región y prefijo; o pasar la política como variable desde el entorno; o un
    `aws_vpc_endpoint_policy` aparte en el entorno, después de la API. Las tres evitan el ciclo.
  - Complemento, solo en secretos propios leídos únicamente desde la VPC: condición `aws:SourceVpce` en su política de
    recurso. No en `rds!` ni en secretos que toque un servicio, una rotación, Terraform o una Lambda fuera de la VPC:
    también los corta (`aws-secrets-manager` §4).
- **En gateway endpoints** el `Principal` debe ser `*` y el rol se filtra con `aws:PrincipalArn` (§4).
- Fuentes: https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-access.html ·
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/vpc-endpoint-overview.html

## 7. Security groups

- **Reglas:** un SG por función; mínimo número de SG; no abrir rangos grandes; referenciar SG en vez de CIDR;
  autorizar solo a principales concretos a modificarlos.
- **Porqué:** son stateful (la respuesta vuelve sola), solo admiten "allow" y se agregan cuando hay varios. Al
  crearse no tienen reglas de entrada y sí una de salida a todo. Referenciar un SG cuenta como una regla sin
  importar su tamaño.
- **Qué no filtran:** DNS del Resolver (VPC+2), DHCP, metadatos, Time Sync. Para filtrar DNS: Resolver DNS Firewall.
- **Terraform:** usar `aws_vpc_security_group_ingress_rule`/`egress_rule` sueltas, que el registry llama la práctica
  actual. No mezclarlas con bloques `ingress`/`egress` en línea: causan diferencias perpetuas.
  Terraform **quita** la regla de salida "allow all" que AWS crea por defecto. Un SG de base de datos o de endpoints
  no necesita salida, porque las respuestas vuelven solas (stateful). Al cerrar el egreso de un SG, su única salida
  será la que se declare.
- **Nota:** al cerrar el egreso abierto de un SG de Lambda, añadir 443 a las prefix lists de S3/DynamoDB solo si
  se usan.
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html ·
  https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html ·
  https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/security_group

## 8. Security group por defecto

- **Regla:** no asociarlo a nada y dejarlo sin reglas.
- **Porqué:** permite todo el tráfico entre sus miembros y todo el egreso; no se puede borrar. Si un recurso se crea
  sin SG explícito, cae en él.
- **Security Hub:** EC2.2 "VPC default security groups should not allow inbound or outbound traffic", severidad
  High, incluido en FSBP: con FSBP suscrito saldrá FAILED si no se gestiona.
- **Terraform:** `aws_default_security_group` sin bloques de reglas: al empezar a gestionarlo, Terraform **borra
  todas** sus reglas de entrada y salida. Quitar el recurso del código no restaura nada; las reglas quedan como estaban.
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/default-security-group.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/ec2-controls.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html ·
  https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/default_security_group

## 9. Network ACL

- **Regla:** quedarse con la NACL por defecto salvo que se necesite una capa extra.
- **Porqué:** las NACL son stateless (hay que permitir puertos efímeros de vuelta), se evalúan por número de regla
  ascendente, 20 reglas por dirección por defecto (hasta 40). La guía de Lambda dice que los SG bastan para la
  mayoría de subredes. No pueden usar prefix lists, lo que complica permitir S3/DynamoDB.
- **NAT:** usa los puertos 1024-65535; una NACL propia en la subred pública debe permitirlos.
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html ·
  https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html

## 10. NAT gateway

- **Regla:** no encenderla sin necesidad; si hace falta, una por AZ o una NAT regional.
- **Porqué:** se cobra por hora y por GB procesado, más la IPv4 pública. us-east-1 (Price List API, AmazonEC2,
  vigente desde 2026-11-01): `NatGateway-Hours` 0,045 USD/h, `NatGateway-Bytes` 0,045 USD/GB; regional
  `USE1-RegionalNatGateway-Hours` 0,045 USD/h por AZ y 0,045 USD/GB. IPv4 pública 0,005 USD/h (AmazonVPC). La página
  de precios solo muestra US East (Ohio), con las mismas cifras. Cada NAT zonal vive en una AZ; si cae, las otras AZ
  que la usan pierden internet. Mandar tráfico de otra AZ suma cargo de transferencia entre AZ.
- **Cuentas del mes (730 h):** una NAT zonal ≈ 32,85 USD + su EIP ≈ 3,65 = ≈ 36,5 USD/mes, sin datos. Alta
  disponibilidad en 2 AZ (2 zonales con 2 EIP, o una regional en 2 AZ con 2 IPv4) ≈ 73 USD/mes. Cifra que usa
  `power-bi` para su gateway; la EC2 del gateway va aparte.
- **Límites:** 5 Gbps escalando a 100 Gbps; 1 M pps escalando a 10 M; 55 000 conexiones simultáneas por IP y
  destino; hasta 8 IP (2 EIP por defecto); 5 NAT por AZ. Sin SG; se controla con NACL.
- **NAT regional:** una sola NAT para toda la VPC, sin subred pública, se expande a la AZ donde haya ENI (hasta
  60 min) y cobra 0,045 USD/h por AZ. No sirve para NAT privada ni en AZ restringidas. Hasta 32 IP por AZ (la
  zonal, 8). En la API es `--availability-mode regional`. Simplifica el módulo: no harían falta subredes públicas
  ni la ruta por AZ.
- **Terraform (proveedor 6.74.0):** `aws_nat_gateway` con `availability_mode = "regional"` y `vpc_id`; no lleva
  `subnet_id` ni `allocation_id`. Sin bloques `availability_zone_address` va en modo automático (AWS elige AZ e IP);
  pasar luego de manual a automático recrea la NAT. `connectivity_type` debe ser `public`. Exporta `route_table_id`
  de una tabla que crea sola; la ruta `0.0.0.0/0` de la tabla privada sigue siendo tuya. El default es `zonal`.
- **Para bajar costo:** gateway endpoints para S3/DynamoDB y endpoints de interfaz para servicios con mucho tráfico.
- **Nota:** una sola NAT en una subred pública con una tabla privada compartida por dos AZ es el antipatrón de una
  NAT para dos AZ. Antes de encenderla en un emulador local, comprobar que acepte el modo regional.
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html ·
  https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/nat_gateway ·
  https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/us-east-1/index.csv ·
  https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html ·
  https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html ·
  https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html ·
  https://aws.amazon.com/vpc/pricing/

## 11. Subredes públicas e internet gateway

- **Regla:** no crear superficie pública que nadie usa.
- **Porqué:** las subredes públicas solo hacen falta para una NAT zonal (o balanceadores). La NAT regional elimina
  esa necesidad. Si IGW y subredes públicas solo existen para la NAT, condicionarlos a su interruptor, o pasar a NAT
  regional y quitarlos. `map_public_ip_on_launch = false` es lo correcto.

## 12. VPC Flow Logs

- **Regla:** activarlos en entornos AWS reales; al menos tráfico `REJECT` para diagnosticar SG.
- **Porqué:** registran IP, puertos y aceptación por ENI, subred o VPC. Se recogen fuera del camino del tráfico, sin
  impacto en latencia. Destinos: CloudWatch Logs, S3 o Firehose. Se pagan como "vended logs" de CloudWatch.
- **Nota:** sin ellos, Security Hub EC2.6 "VPC flow logging should be enabled in all VPCs" (Medium, FSBP) sale
  FAILED. Opción barata: destino S3 (bucket con lifecycle) o CloudWatch con retención corta, a nivel de VPC.
  GuardDuty analiza flow logs por su cuenta para su detección base; no requiere que se activen (`aws-deteccion`),
  pero eso no satisface EC2.6.
- **Precio us-east-1** (Price List API, AmazonCloudWatch, publicada 2026-11-25), primeros 10 TB del mes:
  CloudWatch Logs 0,50 USD/GB (clase Infrequent Access 0,25), S3 0,25 USD/GB (`USE1-S3-Egress-Bytes`) + 0,03 USD/GB
  si se convierte a Parquet, Firehose 0,25 USD/GB. Se suma el almacenamiento del destino.
- **Terraform:** `aws_flow_log` con `vpc_id`, `traffic_type` (`ACCEPT`, `REJECT` o `ALL`; obligatorio con
  `vpc_id`), `log_destination_type` (default `cloud-watch-logs`; `s3` no necesita `iam_role_arn`) y
  `max_aggregation_interval` (default 600 s; 60 da más detalle).
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html ·
  https://aws.amazon.com/cloudwatch/pricing/ ·
  https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonCloudWatch/current/us-east-1/index.json ·
  https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/flow_log ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/ec2-controls.html ·
  https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-best-practices.html

## 13. VPC Block Public Access

- **Regla:** evaluarlo por cuenta y región; si se activa, `bidirectional` mientras no haya NAT, `ingress-only` si
  se enciende la NAT.
- **Porqué:** bloquea de forma autoritativa el tráfico por IGW y EIGW (y por tanto NAT, ALB/NLB públicos) en toda la
  cuenta y región. No afecta VPN, transit gateway ni tráfico privado. Una exclusión se aplica a una VPC o subred;
  hay hasta 50 exclusiones por cuenta y región (ajustable).
  Se puede imponer con política declarativa de Organizations. Tarda unos minutos en aplicar.
- **Nota:** en `bidirectional` la NAT deja de funcionar: si se activa, documentarlo y atarlo al interruptor de la NAT.
  FSBP incluye EC2.172 "EC2 VPC Block Public Access settings should block internet gateway traffic": sin BPA sale
  FAILED. En Terraform: `aws_vpc_block_public_access_options`.
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/security-vpc-bpa.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html ·
  https://docs.aws.amazon.com/vpc/latest/userguide/security-vpc-bpa-basics.html

## 14. Cuotas que vigilar

- VPC por región 5; subredes por VPC 200; IGW por región 5; EIP por región 5; NAT por AZ 5.
- SG por región 2 500; 60 reglas de entrada y 60 de salida por SG; 5 SG por ENI (hasta 16; reglas × SG ≤ 1 000).
- ENI por región 5 000 (por AZ).
- Tablas de rutas por VPC 200; 500 rutas por tabla.
- Endpoints de interfaz por VPC 50; gateway 20 por región y 255 por VPC; política de endpoint 20 480 caracteres
  (no ajustable).
- Fuentes: https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html ·
  https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-limits-endpoints.html
