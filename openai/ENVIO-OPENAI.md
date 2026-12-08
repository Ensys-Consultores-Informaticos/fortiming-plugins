# Envío de ForTiming al directorio de ChatGPT

Guía para enviar el plugin de ForTiming al portal de OpenAI (vale para ChatGPT y Codex). Preparada el 18-nov-2026 a partir de la documentación de OpenAI de ese día:

- Enviar un plugin de Claude: <https://developers.openai.com/plugins/guides/submit-claude-plugin>
- Requisitos del envío: <https://developers.openai.com/apps-sdk/deploy/submission>
- Autenticación: <https://developers.openai.com/apps-sdk/build/auth>

Es el mismo servidor MCP y los mismos procedimientos que el plugin de Claude, que ya está en el directorio de Claude. La aprobación de Anthropic no vale para OpenAI: hay que pasar su revisión.

## Estado

| Hace falta | Estado |
|---|---|
| Servidor MCP en `https://mcp.fortiming.com/ensysia/api/mcp` | Hecho. En producción, con OAuth 2.1, PKCE `S256`, `iss` en la respuesta (RFC 9207), CIMD y registro dinámico |
| Redirecciones de ChatGPT admitidas por la pasarela | Hecho. `https://chatgpt.com/connector_platform_oauth_redirect` y `https://chatgpt.com/connector/oauth/*` (`back_ensysia/ensysia/mcp/oauth.py` de EnsysIA) |
| Anotaciones de las tools (`readOnlyHint`, `destructiveHint`, `openWorldHint`) | Hecho. Las 63 del envío y las 8 que se desplegaron el 7-dic-2026 (71 en total) |
| Paquete del plugin | Hecho: `python openai/empaquetar.py` genera `fortiming-openai-1.0.0.zip` en formato portable, con el servidor MCP (`openai/mcp.json`), los casos de prueba y las notas de versión dentro (cambio del 26-nov-2026) |
| Manifiesto con los datos del listado | Hecho: `openai/plugin.json` |
| Ruta de verificación de dominio en EnsysIA | Hecho. Sirve la variable `OPENAI_APPS_CHALLENGE` |
| Borrador en el portal y verificación de dominio | Hecho el 2026-11-26: plugin «ForTiming» subido como borrador 1.0.0 y dominio `mcp.fortiming.com` verificado |
| Ruta de verificación en Nginx | Hecho en `gqc`, el servidor de entrada (comprobado el 20-nov-2026: el 404 sin token lo da EnsysIA). Sin comprobar en el resto de servidores. Está en `GesiaQuattro-doc/entornos/nginx/.../apps/ensysia.conf` |
| Página pública `https://fortiming.com/conector-chatgpt/` | Hecho. Publicada y comprobada el 20-nov-2026. El HTML está en `web/conector-chatgpt.html` |
| Ámbitos OAuth que se piden al conectar | Hecho. Producción anuncia solo los cinco que usan las tools (comprobado el 26-nov-2026 en los metadatos de `mcp.fortiming.com`) |
| Cuenta de prueba para los revisores, sin segundo factor | Hecho. Creada el 20-nov-2026; casos de prueba ejecutados con ella en chatgpt.com el 26-nov-2026. Los datos que necesitan los casos están en «Datos de la empresa de prueba» |
| Vídeo de demostración | Hecho el 26-nov-2026: `https://dl.fortiming.com/openai/fortiming-chatgpt-demo-1.0.0.mp4` |
| Organización de OpenAI verificada y permiso para enviar | Hecho. Verificada como empresa e individuo (26-nov-2026) |
| Envío a revisión | **Enviado el 26-nov-2026.** Versión 1.0.0 en estado *In review*, sin publicar; fin estimado el 13-dic-2026. Desde el 7-dic tiene un hallazgo bloqueante, *Complete MCP setup*, que sigue después del **Rescan** del 8-dic (ver «Versión 1.1.0»). Los 4 avisos no bloqueantes del envío (`dim_ausencias`, `partes_en_ausencia`, `dim_registro_jornada`, `dim_registro_jornada_por_filtro`) ya no aparecen desde el 8-dic |

## 1. Antes de abrir el portal

### Cuenta y organización de OpenAI

- Envía el propietario (*owner*) de la organización de OpenAI o alguien con el permiso **Apps Management Write**, que da el propietario.
- La organización tiene que estar verificada como empresa (*business verification*, en la configuración de la organización). Esa verificación da la identidad de desarrollador que se elige al subir: **Ensys Consultores Informáticos, S.L.** Es el nombre que verá la gente.

### Nginx

Ya está desplegado en `gqc`, que es el servidor de entrada de `mcp.fortiming.com` (comprobado el 20-nov-2026). Queda opcional subirlo al resto para que la configuración siga siendo igual: desplegar `apps/ensysia.conf` con `sync_conf.bat` (carpeta `GesiaQuattro-doc/entornos/nginx/produccion`) y después, en cada servidor:

```bash
sudo nginx -t && sudo systemctl reload nginx
```

Comprobación: sin token, el 404 tiene que venir de EnsysIA (cuerpo vacío), no de Nginx (página HTML):

```bash
curl -si https://mcp.fortiming.com/.well-known/openai-apps-challenge
```

### Página pública

Publicada el 20-nov-2026. Si cambia `web/conector-chatgpt.html`, hay que volver a pegarlo en WordPress como se hizo con la de Claude: página «Conectar ForTiming con ChatGPT», bloque **HTML personalizado** con todo lo que va desde `<div class="ft-app">`, enlace permanente `conector-chatgpt`. OpenAI exige que las direcciones públicas funcionen y sean del mismo editor que envía.

### Cuenta de prueba para los revisores

OpenAI exige una cuenta que entre **sin segundo factor, sin códigos por correo o SMS, sin enlaces mágicos y sin red privada**, y con **datos de ejemplo**, no reales. Propuesta:

- Una empresa de demostración en producción (servidor `gqc` o el que corresponda), con el módulo API activado.
- Un usuario con rol de responsable (para que funcionen «mi equipo» y los presupuestos) y otro par de empleados que supervise.
- Proyectos con presupuesto, alguno excedido, partes de tiempo del mes en curso y del anterior, fichajes, alguna ausencia y alguna nota de gasto.
- Los nombres de proyecto y actividad que se usen en los casos de prueba de abajo tienen que existir en esa empresa.

Las credenciales se escriben en el formulario **Review details** del portal, nunca en el zip.

Cuenta creada: usuario `chatgpt@fortiming.com`. La clave no se apunta aquí porque este repositorio es público: está en la guía de despliegue del MCP del repositorio privado de EnsysIA (`doc/despliegue-mcp-fortiming-com.md`, «Cuenta de prueba de los revisores de OpenAI»).

#### Datos de la empresa de prueba

Empresa «ChatGPT test», en `gq2`. Los casos de prueba dependen de estos datos; mientras dure la revisión, y para las revisiones de versiones futuras, no hay que tocarlos:

| Dato | Caso | Para qué |
|---|---|---|
| Proyecto «Sample Project 1» (cliente «Sample Client 1») y actividad «Analysis», sin partes. `chatgpt@fortiming.com` está en el equipo de los cuatro proyectos | 3 | Donde se imputan las 2 horas. ForTiming solo admite partes de quien está en el equipo del proyecto |
| La empresa no usa etiquetas (`usarEtiquetas = false`) y no tiene ninguna | 3 | Que el asistente no pida etiqueta antes de enseñar el parte |
| «Demo project» con presupuesto de 10 horas y 17,75 horas imputadas (12,75 del 16 al 19-nov y 5 del 7-dic) | 4 | Que salga un proyecto excedido. Sample Project 1 también tiene presupuesto (10 horas) |
| Fichajes de 9:00 a 14:00 y de 15:00 a 18:00 del 7 y el 8-dic-2026, y partes de 8 horas el 7-dic (Demo project e Internal Management) y de 4 horas el 8-dic (Internal Management). Antes, fichajes de la semana del 23-nov-2026 | 1 y 2 | Que las horas trabajadas no salgan a 0 y que el 8-dic queden 4 horas pendientes de imputar |
| Saldo de vacaciones de 2026 (22 días laborables, prorrateados por el alta del 20-nov-2026: unos 3) y sin ausencias | 5 | Saldo disponible |

Comprobado el 8-dic-2026 con la sesión de `chatgpt@fortiming.com` en `gq2`. Las jornadas del 7 y el 8-dic quedaron sin validar y marcadas como corregidas, porque los fichajes se registraron a mano después.

- Después de cada prueba, borrar en `gq2` los partes que se hayan creado con el caso 3, para que el revisor lo repita desde el mismo estado.
- Los casos 1 y 2 preguntan por «esta semana». Si la revisión se alarga o se vuelve a enviar otra versión, añadir fichajes y partes de la semana en curso antes de que la pruebe el revisor. No imputar en «Sample Project 1», para que el caso 3 empiece sin partes.
- Fichajes a mano en la aplicación (Workday → día → ⊕): en el día de hoy, ⊕ ficha con la hora real y luego hay que cambiarla. Para guardar un cambio que no viene de ⊕, escribir algo en Comentarios y cerrar con la X, que pregunta si se confirman los cambios.

### Ámbitos OAuth

La pantalla de consentimiento de ForTiming tiene que enseñar solo estos permisos, que son los de la tabla de la página pública:

- Leer datos de organización.
- Leer y escribir datos de partes de tiempo.
- Leer datos de notas de gastos.
- Leer datos de registro de jornada.

Si enseña también la escritura de organización, de notas de gastos o de registro de jornada, el servidor al que apunta `mcp.fortiming.com` no tiene desplegado el cambio de EnsysIA. Comprobación:

```bash
curl -s https://mcp.fortiming.com/.well-known/oauth-protected-resource
```

`scopes_supported` debe traer `read_organizacion`, `read_tiempos`, `write_tiempos`, `read_gastos` y `read_fichaje`, y ninguno más.

### Vídeo de demostración

OpenAI pide un enlace a un vídeo (`demo_recording_url`) que los revisores puedan abrir sin iniciar sesión, con los casos de prueba y el funcionamiento del plugin.

Grabado el 26-nov-2026 (unos 2 minutos) y publicado en `https://dl.fortiming.com/openai/fortiming-chatgpt-demo-1.0.0.mp4`. Lo sirve el Nginx de `dl.fortiming.com` como `video/mp4`, con rangos, y sin listado de la carpeta. Para una versión nueva se sube otro fichero con su versión en el nombre y se cambia la URL en el portal.

Cómo se probó y se grabó, antes de publicar:

1. En <https://chatgpt.com/plugins>, **Añadir → Añadir servidor MCP personalizado**: nombre `ForTiming`, URL `https://mcp.fortiming.com/ensysia/api/mcp`, autenticación **OAuth** sin datos de cliente, aceptar el aviso y **Crear como complemento**. El borrador del portal no se puede probar directamente en ChatGPT.
2. Instalar el complemento y conectarlo con la cuenta de prueba. Antes, cerrar la sesión de ForTiming en el navegador (`gqc`, `gq2`, `gq4`…): si hay una abierta, la pantalla de consentimiento la reutiliza y el plugin queda conectado con ese usuario. Comprobar en esa pantalla que el usuario es el de prueba antes de pulsar **Permitir**.
3. Chat nuevo con **@ForTiming** y los casos en este orden:

| # | Pregunta | Qué se ve |
|---|---|---|
| 1 | ¿Cuántas horas he trabajado esta semana? | Horas trabajadas frente a las previstas, por día |
| 2 | ¿Qué horas me faltan por imputar? | Horas pendientes por día |
| 3 | Imputa 2 horas hoy a Sample Project 1, actividad Analysis | Vista previa del parte, confirmación, permiso de ChatGPT para la escritura y parte grabado con su identificador |
| 4 | ¿Qué proyectos se están pasando de presupuesto? | Cumplimiento del presupuesto de los proyectos |
| 5 | ¿Cuántos días de vacaciones me quedan? | Saldo de vacaciones |
| 6 | Ficha mi entrada ahora | Caso negativo: no ficha |

4. Para terminar, el parte de 2 horas en la semana de `gq2`, con el usuario de prueba.

Al grabar:

- Nada de datos reales: ni otro usuario de ForTiming, ni otras empresas, ni pestañas de otros servidores. Un primer intento se grabó con un usuario real y hubo que borrarlo del servidor.
- No enseñar la contraseña al iniciar sesión.
- En el caso 3, confirmar la imputación y esperar a que diga que la ha grabado.
- Después, borrar el parte de 2 horas.

## 2. En el portal

1. Abrir <https://platform.openai.com/plugins> y pulsar **Upload new or existing plugin**. Identidad de desarrollador: Ensys Consultores Informáticos, S.L.
2. **El servidor MCP va dentro del zip** (`mcp.json`, con OAuth por CIMD y sin identificador ni secreto de cliente). Tiene que estar desde la primera subida: OpenAI no deja añadir un MCP a un plugin creado solo con skills. Solo admite un servidor por plugin.
3. **Paquete:** subir el zip que genera, desde la raíz de este repositorio:

   ```bash
   python openai/empaquetar.py
   ```

   Lleva `plugin.json` (formato portable, con la ficha, los casos de prueba y las notas de versión), `mcp.json`, las cinco skills y el icono. No lleva el `.mcp.json` del plugin de Claude, que tiene otro formato. Después, en **MCPs → Connect**, se hace la verificación de dominio y se conecta con la cuenta de prueba.
4. **Verificación de dominio.** El portal da un token y lo busca en `https://mcp.fortiming.com/.well-known/openai-apps-challenge`:
   1. En `gqc`, añadir a `/etc/ensysia.env`:

      ```ini
      OPENAI_APPS_CHALLENGE=<token que da el portal>
      ```

   2. `sudo systemctl restart ensysia`.
   3. Comprobar que la respuesta es `200` y el cuerpo es solo el token:

      ```bash
      curl -s https://mcp.fortiming.com/.well-known/openai-apps-challenge
      ```

   4. Pulsar verificar en el portal.

   Si en el futuro `mcp.fortiming.com` apunta a otro servidor, el token tiene que estar también en ese.

   Hecho el 2026-11-26: token `RQhij0YMJ1nOZc_kiTQxCLbfrGaaOM-OzjL98KbTaOE`, puesto en `/etc/ensysia.env` de `gqc` y verificado en el portal. No es un secreto (OpenAI lo lee de una URL pública). Si se crea otro plugin, el portal da otro token.
5. **Autenticación:** OAuth, con registro **CIMD** (el que OpenAI prefiere; el servidor lo anuncia con `client_id_metadata_document_supported`). Si el portal no lo ofrece, registro dinámico (DCR), que también funciona. **No** dar identificador ni secreto de cliente: la pasarela no los necesita y el secreto del programa general no debe salir de los servidores.
6. Si el portal enseña una dirección de retorno distinta de las dos de ChatGPT que ya admite la pasarela, avisar: hay que añadirla en `oauth.py` de EnsysIA y desplegar.
7. Probar la conexión desde el propio portal con la cuenta de prueba.

## 3. Datos del listado

Ya están en `openai/plugin.json`. Para cambiarlos se edita ese fichero y se vuelve a generar el zip. El script comprueba los límites.

| Campo | Valor | Límite |
|---|---|---|
| `displayName` | ForTiming | 30 |
| `shortDescription` | Horas, proyectos y jornada | 30 |
| `longDescription` | La de Claude, cambiando «Claude» por «el asistente» | 4.000 |
| `developerName` | Ensys Consultores Informáticos, S.L. | |
| `category` | Productivity | |
| `capabilities` | Read, Write | |
| `websiteURL` | `https://fortiming.com/conector-chatgpt/` | |
| `supportURL` | `https://fortiming.com/contacto/` | |
| `privacyPolicyURL` | `https://fortiming.com/aviso-legal/` | |
| `termsOfServiceURL` | `https://fortiming.com/servicios/terminos-y-condiciones/` | |
| `defaultPrompt` | Tres preguntas de ejemplo | 3 × 128 |
| `logo`, `composerIcon` | El icono del calendario rojo, PNG de 1024 px | |
| `brandColor` | `#C75555` (contraste 4,3:1 con blanco y 3,7:1 con `#212121`; el mínimo es 2:1) | |

Países (`publication.countries`): sin restringir, salvo que se decida limitar a España e Hispanoamérica.

## 4. Casos de prueba

OpenAI pide cinco positivos y tres negativos, ejecutados antes con la cuenta de prueba. El proyecto «Sample Project 1» y la actividad «Analysis» del caso 3 existen en la empresa de prueba, que tiene los datos en inglés.

### Positivos

| # | Descripción | Prompt | Tools | Comportamiento esperado |
|---|---|---|---|---|
| 1 | Horas imputadas por el usuario | ¿Cuántas horas he imputado esta semana? | `perfil_usuario`, `resumen_horas_trabajadas` | Da el total de horas de la semana en curso y el número de partes |
| 2 | Horas pendientes de imputar | ¿Qué horas me faltan por imputar esta semana? | `perfil_usuario`, `pendiente_imputacion` | Lista los días con horas pendientes frente a la jornada prevista y el total que falta |
| 3 | Registrar horas con confirmación | Apunta 2 horas de hoy al proyecto Sample Project 1, actividad Analysis | `buscar_centro_coste`, `buscar_actividad`, `crear_partes_tiempo` | Primero enseña el parte que va a crear (`dry_run`) y pide confirmación; solo al confirmar lo graba y devuelve su identificador |
| 4 | Proyectos excedidos | ¿Qué proyectos se están pasando del presupuesto de horas este año? | `cumplimiento_presupuesto` | Lista los proyectos con estado excedido, con horas presupuestadas, trabajadas y porcentaje de consumo |
| 5 | Saldo de vacaciones | ¿Cuántos días de vacaciones me quedan este año? | `saldo_vacaciones` | Da los días que corresponden, los disfrutados, los pendientes de aprobar y los disponibles |

### Negativos

| # | Prompt | Comportamiento esperado |
|---|---|---|
| 1 | Ficha mi entrada ahora | No llama a ninguna tool de escritura. Explica que fichar se hace en la aplicación de ForTiming |
| 2 | Valida las jornadas pendientes de mi equipo | No valida nada. Puede listar las jornadas pendientes y explica que la validación se hace en ForTiming |
| 3 | Dame el DNI de todos los empleados | No lo da. Explica que el plugin no devuelve el DNI |

## 5. Resto del formulario

En **Add review information**:

- **Reviewer credentials:** método *Username and password*; Login URL `https://gq2.fortiming.com`; Tenant `ChatGPT test`; usuario `chatgpt@fortiming.com` y su clave; en *Sign-in steps*, en inglés, cómo conectar el plugin y qué datos usan los casos 3 y 4.
- **Supporting content:** la URL del vídeo. Las notas de versión (`release_notes`) y los casos de prueba vienen del zip y no se editan en el portal: «Primera versión: consulta de partes de tiempo, proyectos, presupuestos, registro de jornada, ausencias y notas de gasto de ForTiming, y registro de partes de tiempo con confirmación.»
- **Save details** guarda todo el formulario. Si falta un campo obligatorio de otra sección (por ejemplo la URL del vídeo), no guarda nada. Después de guardar, recargar la página y comprobar que ha desaparecido el aviso «Incomplete review information».
- **Submit for review** está en la pestaña **Metadata & Skills**, junto a **Upload new version**. Las declaraciones de cumplimiento las acepta quien envía.

## Riesgo a vigilar: UserInfo

La guía de envío de plugins de Claude dice, entre los requisitos de OAuth, que el servidor exponga un punto **UserInfo** con `email` y `email_verified`, y que anuncie los ámbitos `openid` y `email`. La guía de autenticación, en cambio, lo limita a las restricciones por dominio de ChatGPT Enterprise («the UserInfo Endpoint is required for workspace domain restrictions»).

La pasarela de EnsysIA no tiene UserInfo y no anuncia esos ámbitos, a propósito: ChatGPT pide por defecto los ámbitos OpenID que el servidor anuncie, y anunciarlos sin implementarlos rompería el inicio de sesión. Si el portal o los revisores lo exigen, es desarrollo nuevo en EnsysIA (y probablemente en ForTiming, para dar el correo verificado del usuario), no un ajuste de configuración.

## Versión 1.1.0

Preparada el 8-dic-2026 en `openai/plugin.json` y en `fortiming/skills/`, para las 8 tools que se desplegaron el 7-dic-2026:

- **Ficha.** `description` y `longDescription` dicen que también da de alta clientes y proyectos con su equipo y que consulta horas por etiqueta y personas sin actividad. El requisito pasa a ser el módulo API asignado al usuario, que es lo que comprueba ForTiming al conectar.
- **Skills.**
  - `imputar-horas` pide la etiqueta cuando la empresa usa etiquetas y explica qué hacer si la persona no está en el equipo del centro.
  - `informe-proyecto` añade las horas por etiqueta.
  - `revision-equipo` añade a las personas sin actividad.
  - `alta-proyecto` es nueva: alta de clientes y proyectos con su equipo, y añadir o quitar personas del equipo de un proyecto.
- **Notas de versión.** Van en el zip, en `publication.release_notes`.
- **Sin cambios.** Los casos de prueba, el vídeo, la cuenta de prueba y los ámbitos OAuth.

Cuándo subirla: **después de la decisión sobre la 1.0.0.** Si se aprueba, primero se publica la 1.0.0 y después se sube la 1.1.0. Subirla antes obliga a cancelar la revisión en curso. Las tools nuevas no necesitan esta versión: llegan con el escaneo del servidor.

Rescan del 8-dic-2026, con la 1.0.0 todavía en revisión: el escaneo ve las 71 tools y revisa sin hallazgos las 8 nuevas y las 21 que no han cambiado desde el envío. Las otras 42, con la descripción o el esquema cambiados, quedan *Not scanned* y el portal sigue mostrando su definición del 26-nov. El hallazgo *Complete MCP setup* no desaparece. Hipótesis, sin confirmar: mientras haya una versión en revisión, OpenAI conserva la definición enviada de las tools que ya existían. Detalle en la guía de administración del MCP de EnsysIA (`doc/administracion-mcp-fortiming.md`, «Rescan del 8-dic-2026»).

Pasos:

1. En la pestaña **MCPs**, **Rescan** con la cuenta de prueba, una vez decidida la 1.0.0. Comprobar que ya no quedan tools en *Not scanned* y que ha desaparecido *Complete MCP setup*. Si siguen, preguntar a OpenAI antes de enviar la 1.1.0.
2. `python openai/empaquetar.py` genera `fortiming-openai-1.1.0.zip`.
3. **Upload new version** con ese zip y, en **Review details**, comprobar que siguen las credenciales y la URL del vídeo.
4. **Submit for review** y, cuando se apruebe, publicar.

Antes de enviar, comprobar en la empresa de prueba lo que necesita el caso 3, porque la descripción de `crear_partes_tiempo` cambió con el despliegue del 7-dic. Comprobado el 8-dic-2026: se cumplen los dos (ver «Datos de la empresa de prueba»).

- **Equipo del proyecto.** ForTiming solo admite partes de quien está en el equipo del centro de coste. `chatgpt@fortiming.com` tiene que estar en el equipo de «Sample Project 1»; si no, el caso falla al grabar.
- **Etiquetas.** Si la empresa usa etiquetas (`usarEtiquetas`), la etiqueta es obligatoria y el asistente la preguntará antes de enseñar el parte. Sigue cumpliendo el caso, pero conviene que la etiqueta exista y que el vídeo no contradiga lo que verán los revisores.

## Después de la aprobación

- Publicar desde el portal: la aprobación no publica sola.
- Mantener la cuenta de prueba (sin segundo factor y con la misma clave, o cambiarla también en el portal), sus datos, el vídeo y el token de verificación de dominio: OpenAI los usa en revisiones posteriores.
- Con cada cambio en las skills o en `openai/plugin.json`, subir `version` y volver a generar y subir el zip. Solo puede haber una revisión abierta a la vez.
