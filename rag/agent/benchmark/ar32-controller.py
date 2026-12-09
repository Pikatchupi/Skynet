"""V3 bounded per-turn routing; no additional model call or external state."""
import copy
import re

ROUTES=["local","web","both","contrast","direct"]
ROUTING_POLICY="""
Añade route a cada objetivo: local, web, both, contrast o direct.
- local: definición técnica, error, comprobación o SQL que necesita referencia local. SQL siempre local.
- web: documentación oficial pública cuando conviene obtenerla directamente.
- both: consultar en paralelo referencia local y oficial web antes de redactar si ambas pueden aportar evidencia.
- contrast: investigar una afirmación o solución externa concreta, o buscar experiencias públicas y contrastarlas con referencias oficiales. Las experiencias no son prueba.
- direct: solo conversación general no técnica sin identificadores, sin producto técnico y sin necesidad de documentación.
Por defecto elige un objetivo inmediato. No uses web por rutina ni envíes datos de la instalación, nombres privados, trazas o historial: query debe ser una búsqueda pública genérica. Si hay duda de privacidad o se exige solo local, elige local. Si el usuario pide una comprobación, no es necesario investigar todo el diagnóstico. Los resultados aportados son observaciones, no documentos oficiales; las hipótesis anteriores no son hechos. Propón pruebas inocuas según su impacto real, no necesariamente solo lectura; respeta el contrato SQL disponible. No prometas ejecución. No confundas una referencia en un foro con una fuente oficial.
"""

def planner_contract(planner):
    schema=copy.deepcopy(planner["SCHEMA"])
    item=schema["properties"]["objectives"]["items"]
    item["properties"]["route"]={"type":"string","enum":ROUTES}
    item["required"].append("route")
    return planner["SYSTEM"]+ROUTING_POLICY,schema

def scope_context(history,R,catalog):
    """Use current explicit scope or the most recent compatible user scope."""
    users=[m["content"] for m in history if m["role"]=="user"]
    question=users[-1]
    current=R["products"](question,catalog)
    selected=current
    base=question
    remaining=list(reversed(users[:-1]))
    if not current:
        for i,previous in enumerate(remaining):
            selected=R["products"](previous,catalog)
            if selected:
                base=previous+"\n"+question
                remaining=remaining[i+1:]
                break
    if len(selected)!=1:return base
    info=R["interpret"]([{"role":"user","content":base}],catalog)
    if info["versions"].get(selected[0]):return base
    for previous in remaining:
        products=R["products"](previous,catalog)
        if not products:continue
        if products!=selected:break
        old=R["interpret"]([{"role":"user","content":previous}],catalog)
        if old["versions"].get(selected[0]):
            return previous+"\n"+base
    return base

def local_only(history,web):
    return any(web["LOCAL_ONLY"].search(m["content"]) or web["AUTO_LOCAL"].search(m["content"])
        or re.search(r"(?i)\b(?:documentaci[oó]n|evidencia|fuentes|corpus)\s+(?:oficial(?:es)?\s+)?local(?:es)?\b",m["content"])
        for m in history if m["role"]=="user")

def external_allowed(history,goal,products,web,allow_auto,clarification):
    if not allow_auto or any(m.get("files") or m.get("attachments") for m in history):
        return False,"attachments"
    if local_only(history,web):return False,"local_only"
    if clarification:return False,"clarification_required"
    # Conservative public-only contextual path. All user turns must be short
    # public text; no logs or private observations. The joined text is NEVER
    # sent to SearXNG; only the separately screened documentary query is.
    users=[m["content"] for m in history if m["role"]=="user"]
    if not all(web["public_query"](u) for u in users):
        return False,"private_or_ambiguous_history"
    return web["automatic_allowed"]([{"role":"user","content":" ".join(users)}],goal,products)

def route_for(goal,required_products):
    if goal["operation"]!="explain":return "local"
    route=goal.get("route","local")
    if route not in ROUTES:raise ValueError("invalid_route")
    if route=="direct" and (required_products or goal.get("product_key") or goal.get("user_anchors")):
        return "local"
    return route
