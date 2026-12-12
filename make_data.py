"""Generates the skills taxonomy and transfer map CSVs (run once; outputs are committed)."""
import csv
from pathlib import Path
D = Path(__file__).parent / "data"

# skill, category, synonyms (| separated, used ONLY by the keyword baseline), description (used by semantic matcher)
TAX = [
("Python","technical","python|pandas|numpy","Writing Python code for data analysis, automation or prototyping"),
("SQL","technical","sql|postgresql|mysql","Writing SQL queries to extract and analyse data from relational databases"),
("Machine learning","technical","machine learning|ml models|scikit-learn","Building, training or evaluating machine learning models"),
("LLM knowledge","technical","llm|large language model|prompt engineering|generative ai","Building products or prototypes using large language models and prompt engineering"),
("Data visualisation","technical","data visualisation|data visualization|tableau|power bi","Building dashboards and charts to communicate data insights"),
("A/B testing","technical","a/b test|ab test|experimentation|split test","Designing and analysing controlled experiments comparing two versions of a product or page"),
("Statistics","technical","statistics|statistical analysis|hypothesis testing","Applying statistical methods such as significance testing and regression"),
("Data analysis","technical","data analysis|analysing data|analyzing data","Analysing datasets to find patterns and answer business questions"),
("Cloud platforms","technical","aws|azure|gcp|cloud platform","Deploying or running applications on cloud infrastructure"),
("API design","technical","api design|rest api|apis","Designing or integrating application programming interfaces"),
("Excel","technical","excel|spreadsheets|vlookup","Using spreadsheets for modelling, reporting and analysis"),
("JavaScript","technical","javascript|typescript|react","Building web front-end applications with JavaScript frameworks"),
("Model deployment","technical","model deployment|mlops|productionising models","Deploying machine learning models into production systems"),
("Product strategy","functional","product strategy|product vision","Defining the long-term vision, target market and strategy for a product"),
("Roadmap ownership","functional","product roadmap|roadmap","Owning and sequencing the product roadmap and deciding what the team builds next"),
("Product analytics","functional","product analytics|funnel analysis|retention analysis","Measuring product usage, funnels, retention and feature adoption with data"),
("Agile methodologies","functional","agile|scrum|kanban|sprint","Working in agile teams using sprints, stand-ups and iterative delivery"),
("Business analytics","functional","business analytics|business intelligence|kpi reporting","Analysing business performance data and reporting KPIs to management"),
("Project coordination","functional","project coordination|project management|project plan","Planning, tracking and coordinating project tasks, timelines and deliverables"),
("Requirements gathering","functional","requirements gathering|business requirements|user stories","Collecting and documenting business and user requirements"),
("User research","functional","user research|user interviews|usability testing","Interviewing and observing users to understand their needs"),
("Market research","functional","market research|competitor analysis|market analysis","Researching markets, customers and competitors"),
("Prioritisation","functional","prioritisation|prioritization|rice scoring|moscow","Ranking competing work items and deciding what to do first and what to drop"),
("Go-to-market","functional","go-to-market|gtm|product launch","Planning and executing product launches and market entry"),
("Client management","functional","client management|account management|client relationships","Managing relationships and expectations of external clients"),
("Process improvement","functional","process improvement|lean|six sigma","Improving and streamlining operational processes"),
("Budgeting","functional","budgeting|budget management|financial planning","Planning and managing budgets and financial forecasts"),
("Recruitment operations","functional","recruitment|payroll|onboarding","Running HR administration such as payroll, onboarding and recruitment logistics"),
("Digital marketing","functional","digital marketing|seo|email campaigns|google analytics","Running online marketing campaigns across email, search and social channels"),
("Sales","functional","sales target|b2b sales|quota","Selling products or services to customers and meeting revenue targets"),
("Stakeholder management","behavioural","stakeholder management|stakeholders","Coordinating and aligning cross-functional teams and senior stakeholders to deliver projects"),
("Communication","behavioural","communication|presentations|presenting","Communicating clearly in writing and presentations to varied audiences"),
("Leadership","behavioural","leadership|led a team|people management","Leading and managing a team of people"),
("Collaboration","behavioural","collaboration|teamwork|cross-functional","Working collaboratively with colleagues across teams"),
("Problem solving","behavioural","problem solving|problem-solving|troubleshooting","Diagnosing complex problems and developing solutions"),
("Negotiation","behavioural","negotiation|negotiating","Negotiating agreements and resolving conflicting interests"),
("Mentoring","behavioural","mentoring|coaching","Coaching and developing junior colleagues"),
("Adaptability","behavioural","adaptability|adaptable|fast-paced","Adapting quickly to changing priorities and environments"),
]
with open(D/"skills_taxonomy.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["skill","category","synonyms","description"]); w.writerows(TAX)

# from_skill, to_skill, strength  (hand-curated; replace/extend with O*NET or ESCO relations)
TR = [
("Business analytics","Product analytics","strong"),
("Data analysis","Product analytics","strong"),
("SQL","Data analysis","strong"),
("Client management","Stakeholder management","strong"),
("Collaboration","Stakeholder management","partial"),
("Prioritisation","Roadmap ownership","strong"),
("Project coordination","Roadmap ownership","partial"),
("Requirements gathering","Roadmap ownership","partial"),
("Market research","Product strategy","partial"),
("User research","Product strategy","partial"),
("Project coordination","Agile methodologies","partial"),
("Machine learning","LLM knowledge","partial"),
("Statistics","A/B testing","strong"),
("Digital marketing","A/B testing","partial"),
("Data analysis","Python","partial"),
]
with open(D/"transfer_map.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["from_skill","to_skill","strength"]); w.writerows(TR)
print("ok", len(TAX), "skills;", len(TR), "transfer pairs")
