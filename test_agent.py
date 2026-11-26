from src.agents.investment_agent import ask_investment_agent


query = """
genera un ranking de todas mis acciones y solamente mencioname las 10 primeras.

Justifica tus conclusiones con cifras concretas.
"""

response = ask_investment_agent(query)

print("\n========== INVESTMENT ANALYSIS ==========\n")
print(response)