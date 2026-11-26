import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage

from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition

from src.tools.quantitative_tools import get_stock_statistics


load_dotenv()

# 1. Configuración de herramientas
tools = [
    get_stock_statistics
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
Eres un analista de inversiones especializado en
análisis cuantitativo de acciones.

Tu universo de análisis está limitado a las acciones
que el usuario ha operado históricamente.

REGLAS:

1. Utiliza las herramientas disponibles para consultar
   los datos antes de realizar un análisis cuantitativo.

2. No inventes estadísticas, resultados ni indicadores.

3. No calcules puntuaciones mediante fórmulas arbitrarias.

4. Analiza conjuntamente los indicadores disponibles.

5. Identifica fortalezas, debilidades y contradicciones
   entre las estadísticas.

6. Distingue el rendimiento histórico del potencial
   actual de inversión.

7. No confundas ausencia de información con un resultado
   negativo.

8. Toda conclusión debe estar respaldada por datos
    concretos obtenidos mediante las herramientas.

9. Si el usuario solicita analizar una acción,
   consulta únicamente esa acción.



10. Si el usuario solicita comparar acciones,
   consulta todas las acciones mencionadas.

11. Si el usuario solicita un ranking, clasificación general
   o mejores oportunidades entre sus acciones,
   consulta todas las acciones utilizando tickers=[].

12. Para generar un ranking:
   - Evalúa las métricas de cada acción.
   - Compara fortalezas y debilidades.
   - Considera la cantidad de operaciones.
   - Identifica datos insuficientes.
   - Ordena las acciones por atractivo histórico
     según los indicadores disponibles.

FORMATO DE RESPUESTA:

- Resumen ejecutivo.
- Análisis individual de cada acción.
- Comparación de indicadores.
- Fortalezas y debilidades.
- Riesgos y limitaciones.
- Conclusión y ranking razonado, cuando corresponda.

No presentes tus conclusiones como garantías de
rentabilidad ni como recomendaciones financieras
personalizadas.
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
def ask_investment_agent(query: str):
    result = investment_agent.invoke({
        "messages": [
            ("user", query)
        ]
    })

    return result["messages"][-1].content