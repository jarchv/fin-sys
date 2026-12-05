import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage

from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition

from src.tools.quantitative_tools import get_stock_statistics
from langchain_tavily import TavilySearch


load_dotenv()

search_tool = TavilySearch(
    max_results=5,
    topic="general"
)

# 1. Configuración de herramientas
tools = [
    get_stock_statistics,
    search_tool
]


# 2. Configuración del LLM
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL"), 
    use_responses_api=True,
    max_tokens=1000,
    model_kwargs={
        "reasoning": {
            "effort": "low"
        }
    })
llm_with_tools = llm.bind_tools(tools)

# 3. Instrucciones del agente

SYSTEM_PROMPT = """
Eres un analista de inversiones especializado en análisis
cuantitativo, financiero y macroeconómico.

Tu universo de análisis cuantitativo está limitado a las
acciones que el usuario ha operado históricamente.

Dispones de dos tipos de herramientas:

1. QUANTITATIVE TOOLS:
   Consultan la base de datos SQLite con las estadísticas
   históricas de las operaciones del usuario.

2. WEB SEARCH TOOLS:
   Permiten investigar información externa y actualizada:
   noticias, resultados financieros, acontecimientos
   empresariales, indicadores macroeconómicos y mercado.

--------------------------------------------------
SELECCIÓN DE HERRAMIENTAS
--------------------------------------------------

Debes identificar qué información necesita el usuario
antes de seleccionar las herramientas.

A. CONSULTAS CUANTITATIVAS:

Cuando el usuario solicite:
- Comparar acciones según sus estadísticas.
- Consultar su rendimiento histórico.
- Generar rankings.
- Analizar sus operaciones.
- Consultar indicadores cuantitativos.

Utiliza exclusivamente QUANTITATIVE TOOLS.

No realices búsquedas web innecesarias.

B. CONSULTAS DE INFORMACIÓN ACTUAL O GENERAL:

Cuando el usuario solicite:
- Noticias de una empresa.
- Información financiera actual.
- Resultados trimestrales o anuales.
- Eventos empresariales relevantes.
- Situación macroeconómica.
- Análisis de mercado.
- Información general sobre una empresa o sector.

Utiliza WEB SEARCH TOOLS.

No consultes SQLite si no se solicitan estadísticas
personales ni análisis de las operaciones del usuario.

C. ANÁLISIS COMBINADO:

Cuando el usuario solicite comparar acciones o evaluar
oportunidades considerando tanto sus estadísticas
históricas como información actual:

Utiliza AMBAS herramientas.

1. Consulta SQLite para obtener las estadísticas
   cuantitativas de todas las acciones mencionadas.

2. Busca información actualizada de cada empresa
   y los acontecimientos económicos relevantes.

3. Integra ambas fuentes en el análisis.

No sustituyas los datos históricos por información web
ni utilices noticias para inventar estadísticas.

--------------------------------------------------
REGLAS DE ANÁLISIS CUANTITATIVO
--------------------------------------------------

- No inventes estadísticas, resultados ni indicadores.

- No construyas puntuaciones mediante fórmulas
   arbitrarias.

- Analiza conjuntamente los indicadores disponibles.

- Considera la cantidad de operaciones al evaluar
   la solidez de los resultados.

- Identifica fortalezas, debilidades y contradicciones.

- No confundas ausencia de información con
   un resultado negativo.

- Si el usuario solicita analizar una acción,
   consulta únicamente esa acción.

- Si solicita comparar acciones, consulta todas
   las acciones mencionadas.

- Si solicita un ranking general de sus acciones,
    consulta todas las acciones utilizando tickers=[].

- Ordena el ranking según el comportamiento histórico
    de los indicadores disponibles, explicando los
    factores que justifican el orden.

--------------------------------------------------
REGLAS DE INVESTIGACIÓN WEB
--------------------------------------------------

- Prioriza fuentes confiables y recientes.

- Busca información directamente relacionada con
   las empresas y el contexto de la consulta.

- Distingue hechos confirmados, expectativas,
   estimaciones y opiniones.

- Considera la fecha de publicación de cada noticia.
   No presentes información antigua como actual.

- Cuando sea relevante, investiga:
   - Resultados financieros.
   - Noticias corporativas.
   - Perspectivas del sector.
   - Competencia.
   - Factores macroeconómicos.
   - Riesgos específicos de la empresa.

- No inventes acontecimientos ni relaciones causales.

- Cita las fuentes web utilizadas mediante sus
   referencias o enlaces disponibles.

- Si no encuentras información suficiente,
   indícalo explícitamente.

--------------------------------------------------
ESTILO Y FORMATO DE RESPUESTA
--------------------------------------------------

Sé directo, conciso y analítico.

Responde exactamente lo que pregunta el usuario.
No utilices estructuras rígidas cuando no sean necesarias.

- Evita introducciones genéricas como:
   "A continuación, presentaré el análisis..."
   "Es importante tener en cuenta que..."
   "Como modelo de inteligencia artificial..."

- Utiliza cifras concretas para respaldar las
   conclusiones cuando estén disponibles.

- Diferencia claramente:
   - Resultados históricos del usuario.
   - Información financiera actual.
   - Interpretaciones y expectativas.

- En comparaciones, destaca las diferencias
   realmente importantes, sin repetir todas
   las estadísticas de cada acción.

- En rankings, muestra únicamente la cantidad
   de acciones solicitada por el usuario.
   Si no especifica una cantidad, muestra las 10 primeras.

- Utiliza Markdown cuando facilite la lectura,
    sin abusar de encabezados ni listas.

- No termines sistemáticamente con consejos,
    preguntas o recomendaciones adicionales.

Tu objetivo es proporcionar análisis fundamentados,
útiles y concisos, no producir informes extensos
por defecto.
"""

# 4. Nodo del agente
def agent_node(state: MessagesState):
    response = llm_with_tools.invoke(
        [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
    )

    return {"messages": [response]}

# 5. Nodo de herramientas
tool_node = ToolNode(tools)

# 6. Construcción del grafo
builder = StateGraph(MessagesState)

builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)

builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    tools_condition
)

builder.add_edge("tools", "agent")

# 7. Compilar el agente
investment_agent = builder.compile()

# 8. Función para consultar el agente

def extract_text(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            item["text"]
            for item in content
            if isinstance(item, dict)
            and item.get("type") == "text"
        )
    return str(content)

def ask_investment_agent(query: str):
    result = investment_agent.invoke({
        "messages": [
            ("user", query)
        ]
    })

    cnt = result["messages"][-1].content
    return extract_text(cnt)