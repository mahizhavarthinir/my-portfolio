"""Verified personal brand data for Mahizhavarthini R ("Mahi").

Contains strictly user-provided facts with zero private personal identifiers
(no phone number, date of birth, gender, or hometown).
"""

from copy import deepcopy

PORTFOLIO_DATA = {
    "profile": {
        "name": "Mahizhavarthini R",
        "casual_name": "Mahi",
        # Leave tamil_name empty until the user confirms exact Tamil spelling.
        "tamil_name": "",
        "title": "Full Stack Developer • B.Tech Artificial Intelligence and Data Science",
        "college": "Sri Shakthi Institute of Engineering and Technology",
        "positioning": "I build AI that actually ships: from multi-agent systems to local LLMs.",
        "roles": [
            "Full Stack Developer",
            "AI Engineer in the making",
            "RAG and Agentic AI Builder",
        ],
        "marquee": "PYTHON • RAG • MULTI-AGENT AI • FASTAPI • REACT • LOCAL LLMs",
        "languages": ["Tamil", "English"],
        "profile_image": "images/profile.png",
        "intro_video": "videos/portfolio-intro.mp4",
        "intro_poster": "images/portfolio-intro-poster.jpg",
        "resume_label": "Download Resume",
    },
    "about": {
        "career_objective": (
            "Motivated B.Tech AI & Data Science student seeking an opportunity to apply "
            "my skills in AI, machine learning, and software development to build reliable "
            "solutions, while learning and contributing within a collaborative engineering team."
        ),
        "strengths": [
            {
                "title": "Quick Learner",
                "detail": "Picked up LangChain, CrewAI, MCP and Ollama while building projects.",
            },
            {
                "title": "Team Collaboration",
                "detail": "Co-authored a research paper with a team.",
            },
            {
                "title": "Clear Communication",
                "detail": "Documents every project with problem statement, objectives, phases and metrics.",
            },
            {
                "title": "Problem Solving & Ownership",
                "detail": "Delivered 6+ applications from design to deployment.",
            },
        ],
        "stats": [
            {"value": 6, "suffix": "+", "label": "Full-Stack AI Apps Shipped"},
            {"value": 80, "prefix": "~", "suffix": "%", "label": "Faster Doc Creation (ProLet AI)"},
            {"value": 2, "prefix": "<", "suffix": "s", "label": "Response Latency"},
            {"value": 1, "suffix": "", "label": "Co-Authored Research Paper"},
            {"value": 83.4, "suffix": "%", "decimals": 1, "label": "B.Tech CGPA (up to 5th Sem)"},
            {"value": 85, "suffix": "%", "label": "12th State Board (2023)"},
            {"value": 98.8, "suffix": "%", "decimals": 1, "label": "10th State Board (2021)"},
        ],
    },
    "skills": {
        "categories": [
            {
                "name": "Languages",
                "items": ["Python", "Java", "HTML", "CSS", "JavaScript", "SQL"],
            },
            {
                "name": "Frameworks & Libraries",
                "items": [
                    "FastAPI",
                    "Flask",
                    "LangChain",
                    "CrewAI",
                    "Scikit-learn",
                    "Pandas",
                    "NumPy",
                    "React.js",
                    "Next.js",
                    "Node.js",
                    "Express",
                ],
            },
            {
                "name": "Databases & AI Models",
                "items": [
                    "PostgreSQL",
                    "SQLite",
                    "MongoDB",
                    "ChromaDB",
                    "Gemini API",
                    "Ollama",
                    "LLaMA 3",
                    "Mistral",
                ],
            },
            {
                "name": "Tools",
                "items": ["Git", "GitHub", "Docker", "VS Code", "Jupyter", "Google Colab"],
            },
            {
                "name": "Core AI Skills",
                "items": [
                    "Machine Learning",
                    "NLP",
                    "Generative AI",
                    "RAG",
                    "Multi-Agent Systems",
                    "Prompt Engineering",
                ],
            },
            {
                "name": "Areas of Interest",
                "items": [
                    "Generative AI & RAG",
                    "Multi-Agent Systems & Agentic AI",
                    "Full-Stack Development",
                    "On-device & Local LLM Deployment",
                ],
            },
        ]
    },
    "projects": [
        {
            "id": "ai-job-automation",
            "title": "AI Job Automation System",
            "subtitle": "Multi-Agent AI Platform",
            "duration": "4 months",
            "description": (
                "Live platform where four AI agents collect job postings, classify them, "
                "analyze a resume and match candidates to suitable roles."
            ),
            "technologies": [
                "React/Next.js",
                "FastAPI",
                "PostgreSQL",
                "LangChain",
                "CrewAI",
                "PyMuPDF",
                "Playwright",
            ],
            "filter_tags": ["AI-ML", "Full-Stack"],
            "github_url": "https://github.com/mahizhavarthinir/job-automation-system",
            "live_url": "",
            "image": "images/project-job-automation.jpg",
        },
        {
            "id": "shopfloor-tracking",
            "title": "Shopfloor Tracking & Costing System",
            "subtitle": "MSME App",
            "duration": "2 months",
            "description": (
                "Secure multi-user app that converts shopfloor production data into exportable "
                "cost reports, with JWT authentication and role-based access. Built during "
                "implant training at OCS Engineering and Construction Pvt Ltd."
            ),
            "technologies": ["Node.js", "Express", "PostgreSQL", "React 18"],
            "filter_tags": ["Full-Stack"],
            "github_url": "",
            "live_url": "",
            "image": "images/project-shopfloor.jpg",
        },
        {
            "id": "prolet-ai",
            "title": "ProLet AI",
            "subtitle": "Multilingual Letter Generator",
            "duration": "3 months",
            "description": (
                "Gemini-powered web app that generates letters in multiple languages; "
                "~80% faster document creation with sub-2-second latency. Deployed on Render."
            ),
            "technologies": ["Gemini API", "React.js", "Python", "Render"],
            "filter_tags": ["AI-ML", "Full-Stack"],
            "github_url": "https://github.com/crickamal227-pixel/PROLET",
            "live_url": "",
            "image": "images/project-prolet-ai.jpg",
        },
        {
            "id": "chat-ollama",
            "title": "Chat-Ollama",
            "subtitle": "Local LLM Chatbot",
            "duration": "2 months",
            "description": (
                "Privacy-first chatbot running 100% on-device in Docker with zero cloud cost; "
                "multi-turn memory and live switching between two models."
            ),
            "technologies": ["Python", "Docker", "Ollama", "LLaMA 3", "Mistral"],
            "filter_tags": ["Local-LLM", "AI-ML"],
            "github_url": "https://github.com/mahizhavarthinir/Chat-Ollama-LLM-Assistant",
            "live_url": "",
            "image": "images/project-chat-ollama.svg",
        },
        {
            "id": "ai-research-assistant",
            "title": "AI Research Assistant",
            "subtitle": "RAG-LLM-MCP Platform",
            "duration": "3 months",
            "description": (
                "Built at Sri Shakthi Institute of Engineering and Technology. Gives cited, "
                "verifiable answers from user documents and live tools, grounded in retrieved "
                "evidence to reduce hallucination."
            ),
            "technologies": ["RAG", "MCP", "FAISS/Chroma", "LangChain", "FastAPI/Node.js", "React", "Docker"],
            "filter_tags": ["AI-ML", "Full-Stack"],
            "github_url": "",
            "live_url": "",
            "image": "images/project-ai-research.jpg",
        },
        {
            "id": "predictive-maintenance",
            "title": "Predictive Maintenance using Machine Learning",
            "subtitle": "Industrial Sensor ML Pipeline",
            "duration": "1 month",
            "description": (
                "End-to-end ML pipeline that predicts equipment failure from sensor data, "
                "from preprocessing to model evaluation."
            ),
            "technologies": ["Python", "Scikit-learn", "Pandas", "NumPy"],
            "filter_tags": ["AI-ML"],
            "github_url": "",
            "live_url": "",
            "image": "images/project-predictive.jpg",
        },
    ],
    "research": [
        {
            "title": "AI Research Assistant: A Unified RAG-LLM-MCP Platform",
            "label": "Co-Authored Research Paper",
            "institution": "Sri Shakthi Institute of Engineering and Technology",
            "publication": "IJRPR",
            "issn": "ISSN 2582-7421",
            "ref_no": "Ref. No. 149603-5",
            "summary": (
                "Presents a unified Retrieval-Augmented Generation, LLM, and Model Context "
                "Protocol architecture delivering cited, evidence-grounded responses."
            ),
        },
        {
            "title": "ProLet AI, Multilingual Letter Generator",
            "label": "Published Work",
            "institution": "IJRPR Publication",
            "publication": "IJRPR",
            "issn": "",
            "ref_no": "Ref. No. 139279-2",
            "summary": (
                "Describes a multilingual Gemini-backed document generation system achieving "
                "~80% faster letter creation with sub-2-second response latency."
            ),
        },
    ],
    "education": [
        {
            "degree": "B.Tech Artificial Intelligence & Data Science (3rd Year)",
            "institution": "Sri Shakthi Institute of Engineering and Technology",
            "period": "2024–2028 (Expected)",
            "score": "CGPA 83.4% up to 5th semester",
        },
        {
            "degree": "Higher Secondary Certificate",
            "institution": "Auxilium Girls Higher Secondary School",
            "period": "State Board • 2023",
            "score": "85%",
        },
        {
            "degree": "SSLC",
            "institution": "Immaculate Matriculation School",
            "period": "State Board • 2021",
            "score": "98.8%",
        },
    ],
    "contact": {
        "email": "mahizhavarthinir@gmail.com",
        "linkedin": "https://linkedin.com/in/mahizhavarthini-ramanathan-6371a23a7",
        "github": "https://github.com/mahizhavarthinir/my-portfolio",
        "leetcode": "https://leetcode.com/u/Mahizhavarthini",
    },
}


def get_portfolio_data() -> dict:
    """Return a deep copy of portfolio data so callers cannot mutate global state."""
    return deepcopy(PORTFOLIO_DATA)
