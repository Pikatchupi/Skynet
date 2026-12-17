---
name: qmd-retrieval
description: Search QMD libraries using progressive retrieval.
---

# QMD Retrieval (búsqueda documental en QMD)

Estrategia genérica de recuperación sobre cualquier biblioteca documental QMD (no solo Oracle). Objetivo: mínima búsqueda redundante, máxima evidencia citable.

## Flujo de recuperación

1. **Identificadores exactos primero con búsqueda léxica.** Cuando se conozca un identificador exacto (código de error, número de documento, nombre de producto/parámetro, ruta, frase literal), comenzar con búsqueda léxica (lex), sin reranking y con un máximo inicial de 5 resultados.
2. **Restringir colecciones.** Si se conoce el producto, la versión o la materia, aplicar el filtro de colección correspondiente (p. ej. producto + versión exacta) antes de buscar.
3. **Escalado progresivo.** Solo si la evidencia inicial es insuficiente, ampliar en este orden:
   - búsqueda semántica (semantic)
   - búsqueda híbrida (híbrida: léxica + semántica)
   - reranking sobre los candidatos ya recuperados
   Cada paso debe justificarse: la evidencia del paso anterior fue insuficiente. No repetir la misma búsqueda con variaciones triviales.
4. **Esquemas de herramientas.** Cuando haya duda sobre parámetros, tipos de búsqueda o filtros disponibles, consultar el esquema de la herramienta (tool_describe) en lugar de adivinar.
5. **Recuperación de fragmentos.** Con los candidatos identificados, traer los fragmentos pertinentes mediante get (o multi_get para varios documentos), en vez de limitarse a los snippets de la búsqueda.

## Citación obligatoria

- Citar siempre el documento original y su referencia documental: fuente, identificador y página/sección cuando QMD la proporcione.
- No inventar información ni referencias. Si la evidencia no aparece en el resultado de QMD, decirlo explícitamente.

## Restricciones

- Evitar búsquedas redundantes: cada consulta nueva debe aportar un criterio distinto (identificador, colección, modo).
- No buscar en el disco local documentos que pertenecen al QMD remoto: la fuente es QMD; el disco local no es un espejo fiable.
- No modificar otras habilidades, la memoria persistente, el prompt del sistema ni la configuración de servicios como efecto colateral de esta estrategia.

## Notas de herramientas QMD

Las herramientas típicas del servidor MCP 'qmd' incluyen: query (búsqueda), get / multi_get (contenido por docid o ruta), metadata (claves/tipos disponibles), list_resources, read_resource y status (colecciones y salud del índice). Verificar nombres y esquemas vigentes con tool_search/tool_describe antes de depender de ellos.
