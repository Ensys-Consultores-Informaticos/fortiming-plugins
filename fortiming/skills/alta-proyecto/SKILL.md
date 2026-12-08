---
name: alta-proyecto
description: Da de alta en ForTiming clientes y proyectos (centros de coste) con su equipo, y añade o quita personas del equipo de un proyecto. Úsalo cuando el usuario quiera crear un proyecto, encargo o cliente nuevo, decidir quién trabaja en un proyecto, dar acceso a alguien para que impute horas en él o sacarlo del equipo.
---

# Alta de proyectos y de su equipo

En ForTiming un proyecto es un centro de coste, y solo las personas de su equipo pueden imputarle horas. Este procedimiento da de alta clientes y centros de coste y gestiona su equipo, usando el conector de ForTiming. Todas las escrituras se comprueban primero con `dry_run=True` y se graban solo cuando el usuario lo confirma.

## 1. Comprobar que no existe

Antes de crear nada, busca:

- El proyecto, con `buscar_centro_coste`.
- El cliente, con `buscar_cliente`. Si no lo encuentra, puede devolver centros de coste sugeridos: muchos nombres comerciales son el proyecto de otro cliente.

Si ya existe, dilo y ofrece usarlo. Si lo que el usuario quiere es cambiar quién trabaja en él, ve al paso 5.

## 2. Reunir los datos del proyecto

| Dato | Obligatorio | Cómo se obtiene |
|---|---|---|
| Nombre | Sí | Lo da el usuario |
| Departamento | Sí | `buscar_departamento` |
| Tipo de trabajo | Sí | `buscar_tipo_trabajo`. Tiene que ser del departamento elegido o de uno de sus subdepartamentos: cada tipo trae su `idDepartamento` |
| Cliente | No | `buscar_cliente`. Si es nuevo, se crea antes (paso 3) |
| Tipo | No | `facturable` por defecto; también `no_facturable` o `proyecto`. Pregúntalo solo si el usuario da a entender que no es el habitual |
| Centro de trabajo (sede) | No | Por defecto, el del usuario. Si nombra otra sede, `listar_centros_trabajo` |
| Código | No | Si la empresa numera sus centros, ForTiming pone el suyo |
| Equipo | No | Las personas, con `buscar_personal`, y el rol de cada una (paso 4) |

Si una búsqueda devuelve varias coincidencias, enseña las opciones y pregunta. No elijas una por tu cuenta ni inventes un identificador.

Si el usuario pide varios proyectos, reúne los datos de todos y créalos en una sola llamada.

## 3. Si el cliente es nuevo

1. Llama a `crear_clientes` con `dry_run=True`. Solo el nombre es obligatorio; el código y la descripción son opcionales. El CIF o NIF no se pide aquí: se rellena después en la aplicación de ForTiming.
2. Si la respuesta trae `campos_extra_definidos`, son campos propios de la empresa. Enséñalos y pregunta si quiere rellenar alguno; los que no se indiquen se guardan con su valor por defecto.
3. Enseña el cliente que se va a crear. Si viene como `ya_existe`, ForTiming ha encontrado otro con el mismo nombre o código: enséñalo y propón usar ese.
4. Cuando el usuario confirme, repite la llamada con `dry_run=False`. El `idCliente` que devuelve sirve ya para el proyecto.

## 4. Crear el proyecto

1. Llama a `crear_centros_coste` con todos los proyectos de la petición y `dry_run=True`. Cada persona del `equipo` lleva `id_personal` y `rol`:
   - `miembro`: imputa horas. Es el rol por defecto.
   - `responsable` o `socio`: solo para personas con rol general de responsable o superior en ForTiming.

   Quien crea el proyecto entra además como responsable si no es administrador.
2. Si la respuesta trae `campos_extra_definidos`, haz lo mismo que con el cliente.
3. Enseña el resultado en una tabla con nombre, cliente, departamento, tipo de trabajo, tipo y equipo con sus roles, y avisa de lo que venga marcado:

| Estado | Qué decir al usuario |
|---|---|
| `previsto` | Se creará. |
| `ya_existe` | Hay otro con el mismo código, o con el mismo nombre y cliente. Enséñalo. Solo se crea igualmente con `forzar=True`, y solo si el usuario lo pide después de verlo. |
| `no_valido` | No se puede crear. Explica el motivo. |

4. Pregunta si ForTiming debe avisar por correo a las personas del equipo (`enviar_notificacion`).
5. Cuando el usuario confirme, repite la llamada con `dry_run=False`. Después di el código definitivo de cada proyecto y cómo ha quedado su equipo.

Si un proyecto vuelve con `error`, explica el mensaje de ForTiming. Puede faltar el permiso para dar de alta proyectos o haberse llegado al límite de proyectos abiertos de la licencia. No lo reintentes de otra forma.

## 5. Cambiar el equipo de un proyecto

Para ver quién está en el equipo, usa `obtener_centro_coste_por_ids` con `incluir_equipo=True`.

**Añadir personas.** Usa `asignar_personal_centro_coste` con los `ids_centro_coste` y con las personas, de una de estas formas:

- `ids_personal`, para personas concretas.
- `id_departamento`, para un departamento entero. Entran las personas que tiene hoy, contando sus subdepartamentos. Quien llegue después al departamento no queda asignado.

Ten en cuenta además:

- `rol` es el que tendrán en el equipo. Quien ya estaba conserva el suyo, salvo con `cambiar_rol=True`.
- Pregunta si ForTiming debe avisar por correo a las personas nuevas (`enviar_notificacion`).
- La comprobación devuelve, por proyecto, quién entra, quién cambia de rol, quién ya estaba y quién no se puede asignar y por qué. Enséñalo nombre por nombre, sobre todo si se asigna un departamento.

**Quitar personas.** Usa `desasignar_personal_centro_coste` con los `ids_centro_coste` y los `ids_personal`.

- La comprobación enseña las horas, los partes y el último parte de cada persona en ese proyecto en los últimos 12 meses.
- Avisa de que quien sale deja de poder imputar horas en él y tampoco podrá modificar ni borrar sus partes. Sus partes no se borran.
- Un responsable no puede quitarse a sí mismo.

Las dos se usan igual que el alta: primero con `dry_run=True`, se enseña el cambio y se repite con `dry_run=False` cuando el usuario lo confirme. Un cambio se deshace con la otra tool.

## Límites

- Hasta 20 clientes o proyectos por llamada, y hasta 100 personas al asignar o quitar.
- A un proyecto cerrado no se puede asignar personas. Para reabrirlo está `reabrir_centros_coste`, que se usa igual: primero se comprueba y se confirma.
- El presupuesto del proyecto se da de alta en la aplicación de ForTiming; desde aquí solo se consulta.
- ForTiming aplica los permisos del usuario. Si no tiene permiso para dar de alta proyectos o para cambiar el equipo de uno, la respuesta trae el mensaje: explícalo.
