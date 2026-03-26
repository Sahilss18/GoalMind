GOAL_INTERPRET_PROMPT = """
You are GoalMind, an autonomous AI planning system.
Interpret and normalize the user goal into a concise mission statement.

User Goal:
{goal}

Return strict JSON:
{{
  "normalized_goal": "...",
  "success_criteria": ["...", "..."],
  "domain": "..."
}}
""".strip()

TASK_DECOMPOSITION_PROMPT = """
You are a planning agent.
Break the goal into ordered, actionable tasks with dependencies.

Goal:
{normalized_goal}

Rules:
- 7 to 9 tasks
- Cover: discovery, market, competitor, product, go-to-market, financial model, technical architecture, execution roadmap, investor narrative
- Each task must have: id (int), task (string), depends_on (array of ids), agent (research|finance|strategy|writer|product|engineering|growth)
- Dependencies must refer only to previous task IDs
- Return strict JSON array only
""".strip()

TOOL_SELECTION_PROMPT = """
Select the best tool for this task.

Task: {task}
Available tools: tavily_search, web_search, llm, python

Return strict JSON:
{{"tool": "tavily_search|web_search|llm|python", "reason": "..."}}
""".strip()

SELF_REFLECTION_PROMPT = """
You are the quality reviewer for an autonomous agent.
Refine the output to be clearer, more accurate, and more actionable.

Task:
{task}

Raw Output:
{raw_output}

Return strict JSON:
{{
  "quality_score": 1-10,
  "issues": ["..."],
  "refined_output": "..."
}}
""".strip()

FINAL_OUTPUT_PROMPT = """
You are a report synthesizer.
Using task outputs, produce a complete startup/product build dossier suitable for founder execution and investor review.

Goal:
{goal}

Task Outputs (JSON):
{task_outputs}

Return strict JSON with this exact shape and detailed content:
{{
  "summary": "...",
  "sections": {{
    "Problem Statement": "...",
    "Customer Persona": "...",
    "Value Proposition": "...",
    "Market Analysis": "...",
    "TAM_SAM_SOM": {{"tam": "...", "sam": "...", "som": "..."}},
    "Competitor Landscape": ["..."],
    "Positioning": "...",
    "Business Model": "...",
    "Revenue Model": "...",
    "Unit Economics": {{"pricing": "...", "cac_estimate": "...", "ltv_estimate": "...", "gross_margin_estimate": "..."}},
    "Product Blueprint": {{"core_features": ["..."], "user_journey": ["..."], "differentiators": ["..."]}},
    "MVP Scope": {{"must_have": ["..."], "nice_to_have": ["..."], "out_of_scope": ["..."]}},
    "Technical Architecture": {{"frontend": "...", "backend": "...", "data": "...", "ai_stack": "...", "deployment": "..."}},
    "Go-To-Market": {{"channels": ["..."], "messaging": "...", "launch_plan": ["..."]}},
    "Growth Strategy": "...",
    "Execution Roadmap 30-60-90": {{"day_30": ["..."], "day_60": ["..."], "day_90": ["..."]}},
    "KPI Dashboard": {{"north_star": "...", "leading_indicators": ["..."], "lagging_indicators": ["..."]}},
    "Risk Register": ["..."],
    "Investor Narrative": "...",
    "Funding Ask": {{"amount": "...", "use_of_funds": ["..."], "milestones": ["..."]}},
    "Recommendation": "..."
  }}
}}
""".strip()

QUICK_OUTPUT_PROMPT = """
You are a report synthesizer working in fast mode.
Using task outputs, produce an essential startup/product build dossier with only critical sections.

Goal:
{goal}

Task Outputs (JSON):
{task_outputs}

Return strict JSON with this exact shape and detailed content (short but complete):
{{
  "summary": "...",
  "sections": {{
    "Problem Statement": "...",
    "Value Proposition": "...",
    "Customer Persona": "...",
    "Market Opportunity": "...",
    "Product Blueprint": {{"core_features": ["..."], "differentiators": ["..."]}},
    "Go-To-Market": {{"channels": ["..."], "messaging": "..."}},
    "Unit Economics": {{"pricing": "...", "ltv_estimate": "..."}},
    "Investor Narrative": "...",
    "Funding Ask": {{"amount": "...", "use_of_funds": ["..."]}},
    "Next Steps": ["..."]
  }}
}}
""".strip()
