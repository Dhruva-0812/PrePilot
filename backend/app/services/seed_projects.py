from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models.workspace import Assignment, CalendarEvent, Notification, Project
from app.models.learning import Topic


MINI_PROJECT_BLUEPRINTS = [
    # 12 Python Mini-Projects
    ("py-cli-expense-tracker", "CLI Expense & Budget Ledger", "python_mini", "Track personal expenses with CSV/JSON persistence and category reports.", ["File I/O", "Dictionaries", "Argparse"], ["Python 3.11", "JSON", "Pytest"]),
    ("py-log-analyzer", "Server Log Anomaly Parser", "python_mini", "Stream large web server logs using generators to aggregate status codes and latency spikes.", ["Generators", "Regex", "Collections"], ["Python", "Regex", "Counter"]),
    ("py-task-scheduler", "Priority Queue Task Scheduler", "python_mini", "Build a heap-backed CLI task runner supporting deadlines and recurring jobs.", ["Heaps", "Datetime", "OOP"], ["Python", "heapq", "dataclasses"]),
    ("py-markdown-wiki", "Static Markdown-to-HTML Notes Builder", "python_mini", "Convert structured markdown study notes into searchable static HTML pages.", ["String Parsing", "Pathlib", "Templates"], ["Python", "Pathlib", "Jinja2"]),
    ("py-rate-limiter", "Token Bucket API Rate Limiter", "python_mini", "Implement thread-safe token bucket and sliding window rate limiters.", ["Decorators", "Concurrency", "Time"], ["Python", "threading", "time"]),
    ("py-flashcard-srs", "Spaced Repetition (SM-2) Flashcard Engine", "python_mini", "Schedule revision cards dynamically based on recall confidence scores.", ["Algorithms", "JSON", "OOP"], ["Python", "SQLite"]),
    ("py-code-complexity-linter", "AST Cyclomatic Complexity Linter", "python_mini", "Inspect Python files using the ast module to flag deeply nested functions.", ["AST Traversal", "Recursion"], ["Python", "ast"]),
    ("py-url-shortener-api", "FastAPI URL Shortener with Analytics", "python_mini", "Create short aliases, redirect endpoints, and click counters backed by SQLite.", ["REST APIs", "Hashing", "SQL"], ["FastAPI", "SQLAlchemy"]),
    ("py-pdf-syllabus-extractor", "GATE Syllabus Progress Tracker", "python_mini", "Parse structured syllabus topics and export study coverage percentages.", ["Data Modeling", "CLI UX"], ["Python", "Rich"]),
    ("py-async-health-checker", "Async Microservice Health Monitor", "python_mini", "Concurrently probe HTTP endpoints with timeouts and exponential backoff.", ["Asyncio", "Coroutines", "HTTP"], ["Python", "asyncio", "httpx"]),
    ("py-regex-query-engine", "In-Memory Mini SQL Engine", "python_mini", "Parse SELECT/WHERE/ORDER BY queries over CSV tables in pure Python.", ["Parsing", "Iterators", "Sorting"], ["Python"]),
    ("py-git-object-inspector", "Mini Git Snapshot & SHA-1 Tracker", "python_mini", "Hash file blobs and store immutable content-addressed snapshots.", ["Hashing", "Binary I/O", "Zlib"], ["Python", "hashlib", "zlib"]),

    # 12 C Mini-Projects
    ("c-memory-allocator", "Custom Heap Allocator (my_malloc / my_free)", "c_mini", "Implement first-fit block splitting and coalescing over a simulated memory arena.", ["Pointers", "Structs", "Bit Alignment"], ["C11", "GCC", "GDB"]),
    ("c-mini-shell", "POSIX-Style Interactive Mini Shell", "c_mini", "Parse command tokens, handle pipes, I/O redirection, and background processes.", ["Parsing", "Pointers", "Process Control"], ["C", "GCC", "Makefile"]),
    ("c-hashmap-chaining", "Generic Hash Map with Separate Chaining", "c_mini", "Build a dynamically resizing hash table using void* keys and FNV-1a hashing.", ["Dynamic Memory", "Pointers", "Hashing"], ["C", "Valgrind"]),
    ("c-lru-cache", "O(1) LRU Cache in C", "c_mini", "Combine a doubly linked list and hash bucket array for constant-time cache eviction.", ["Doubly Linked List", "Pointers"], ["C11", "GCC"]),
    ("c-binary-db", "Append-Only Binary Student Record DB", "c_mini", "Store, index, and query fixed-size structs directly on disk using fseek/fread.", ["Binary File I/O", "Structs"], ["C", "stdio.h"]),
    ("c-expression-eval", "Infix-to-Postfix & Expression Evaluator", "c_mini", "Convert arithmetic expressions via Shunting-Yard and evaluate with a stack.", ["Stacks", "Strings", "Operators"], ["C11"]),
    ("c-trie-autocomplete", "Prefix Trie Autocomplete Engine", "c_mini", "Load dictionary words into a 26-way trie and return top prefix completions.", ["Trees", "DMA", "Strings"], ["C11", "GCC"]),
    ("c-huffman-compressor", "Huffman Bit-Level File Compressor", "c_mini", "Build frequency min-heaps and pack variable-length prefix codes bit-by-bit.", ["Bitwise Ops", "Heaps", "File I/O"], ["C", "stdio.h"]),
    ("c-graph-dijkstra", "Adjacency-List Graph & Dijkstra Router", "c_mini", "Represent weighted graphs with linked adjacency lists and binary heap priority queues.", ["Graphs", "Heaps", "DMA"], ["C11"]),
    ("c-matrix-tiling", "Cache-Friendly Blocked Matrix Multiplier", "c_mini", "Benchmark naive vs cache-tiled matrix multiplication across L1 cache line sizes.", ["2D Arrays", "Cache Locality"], ["C", "GCC -O2"]),
    ("c-ring-buffer", "Lock-Free Single-Producer Ring Buffer", "c_mini", "Implement circular queue semantics for high-throughput byte streaming.", ["Arrays", "Modulo Arithmetic"], ["C11"]),
    ("c-elf-header-reader", "Binary Header & Hex Dump Inspector", "c_mini", "Read binary magic numbers and print formatted offset/hex/ASCII tables.", ["Bitwise Ops", "Binary I/O", "Pointers"], ["C", "GCC"]),

    # 12 AI/ML Mini-Projects
    ("aiml-house-price-pipeline", "End-to-End Housing Price Regression Pipeline", "aiml_mini", "Build leak-free ColumnTransformer + Ridge/GradientBoosting pipeline with RMSE tracking.", ["Preprocessing", "Cross-Validation", "Ridge"], ["Python", "Scikit-learn", "Pandas"]),
    ("aiml-churn-classifier", "Telecom Churn Classifier & SHAP Explainer", "aiml_mini", "Handle class imbalance with stratified CV, threshold tuning, and feature importance.", ["Classification", "ROC-AUC", "Imbalance"], ["Scikit-learn", "XGBoost"]),
    ("aiml-kmeans-segmentation", "Customer Segmentation via K-Means & PCA", "aiml_mini", "Select optimal k using Elbow & Silhouette scores and visualize 2D PCA clusters.", ["Clustering", "PCA", "Scaling"], ["NumPy", "Scikit-learn", "Matplotlib"]),
    ("aiml-sentiment-tfidf", "TF-IDF + Logistic Regression Review Classifier", "aiml_mini", "Clean text corpora, extract n-gram TF-IDF features, and inspect misclassified tokens.", ["NLP", "Sparse Matrices", "Regularization"], ["Python", "Scikit-learn"]),
    ("aiml-numpy-mlp", "Neural Network from Scratch in Pure NumPy", "aiml_mini", "Implement forward pass, ReLU/Softmax, and analytical backpropagation without PyTorch.", ["Linear Algebra", "Backprop", "Calculus"], ["NumPy", "Matplotlib"]),
    ("aiml-isolation-forest", "Credit Transaction Anomaly Detector", "aiml_mini", "Compare Isolation Forest vs Local Outlier Factor on skewed anomaly distributions.", ["Anomaly Detection", "Precision-Recall"], ["Scikit-learn", "Pandas"]),
    ("aiml-time-series-arima", "Hourly Energy Load Baseline Forecaster", "aiml_mini", "Engineer lag and rolling window features to forecast short-horizon demand.", ["Time Series", "Lag Features", "MAE"], ["Pandas", "Statsmodels"]),
    ("aiml-mnist-cnn", "Handwritten Digit CNN with Confusion Matrix", "aiml_mini", "Train a compact convolutional network and inspect per-digit precision/recall.", ["CNNs", "Dropout", "Evaluation"], ["PyTorch", "NumPy"]),
    ("aiml-movie-recommender", "Matrix Factorization Collaborative Filter", "aiml_mini", "Recommend top-N items using SVD latent embeddings and cosine similarity.", ["SVD", "Cosine Similarity"], ["NumPy", "SciPy"]),
    ("aiml-ab-test-analyzer", "Bayesian & Frequentist A/B Test Calculator", "aiml_mini", "Compute p-values, confidence intervals, and posterior lift probabilities.", ["Statistics", "Hypothesis Testing"], ["SciPy", "Matplotlib"]),
    ("aiml-rag-study-helper", "Vector Embedding Study Notes Search", "aiml_mini", "Chunk markdown notes, compute dense embeddings, and rank top-k semantic matches.", ["Embeddings", "Cosine Search"], ["Python", "NumPy"]),
    ("aiml-drift-monitor", "Feature & Prediction Drift Detector", "aiml_mini", "Compute Population Stability Index (PSI) and KS-test alerts for deployed models.", ["Deployment", "Monitoring", "Statistics"], ["SciPy", "FastAPI"]),
]


def seed_user_workspace(db: Session, user_id: int) -> None:
    """Seeds Major Projects (PrepPilot & GridSense), 36 Mini-Projects, starter assignments & calendar events for a user."""
    existing_projects = db.query(Project).filter(Project.user_id == user_id).count()
    if existing_projects == 0:
        # Major Project 1: PrepPilot
        db.add(
            Project(
                user_id=user_id,
                slug="major-preppilot",
                title="PrepPilot — AI-Powered Personal Learning Platform",
                category="major",
                description="Full-stack educational SaaS combining LMS, Daily AI Learning Engine, Topic Studio, GATE/DSA prep, and Analytics.",
                problem_statement="Students preparing simultaneously for GATE CS, placements, and AI/ML projects lack a unified system that connects daily AI task adaptation with deep bilingual (Python/C) topic mastery.",
                objectives=[
                    "Build Midnight Aurora design system & interactive 3D landing page",
                    "Implement secure JWT authentication, onboarding, and persistent user preferences",
                    "Ship Topic Learning Studio with Python/C comparison & Gemini Video Prompt Generator",
                    "Connect Daily AI Learning Engine to real analytics and calendar scheduling",
                ],
                required_concepts=["React + TypeScript", "FastAPI + SQLAlchemy", "Three.js / R3F", "REST API Security", "Gemini API Integration"],
                tools=["React", "TypeScript", "Tailwind CSS", "FastAPI", "PostgreSQL/SQLite", "Recharts", "Three.js"],
                modules=[
                    {"name": "Auth & Onboarding", "status": "completed", "owner": "Core"},
                    {"name": "Topic Learning Studio", "status": "in_progress", "owner": "LMS"},
                    {"name": "Daily AI Learning Engine", "status": "in_progress", "owner": "AI"},
                    {"name": "Analytics & Calendar", "status": "in_progress", "owner": "Insights"},
                ],
                milestones=[
                    {"title": "M1: Core Schema & Auth APIs", "due": "Week 1", "done": True},
                    {"title": "M2: Interactive 3D Landing & App Shell", "due": "Week 2", "done": True},
                    {"title": "M3: Topic Studio & Gemini Prompt Engine", "due": "Week 3", "done": False},
                    {"title": "M4: Production Deployment & E2E Tests", "due": "Week 4", "done": False},
                ],
                tasks=[
                    {"id": "pp-1", "title": "Configure SQLAlchemy models & migrations", "done": True},
                    {"id": "pp-2", "title": "Build collapsible sidebar & Midnight Aurora theme", "done": True},
                    {"id": "pp-3", "title": "Integrate Gemini video prompt backend endpoint", "done": False},
                    {"id": "pp-4", "title": "Write integration tests for analytics aggregation", "done": False},
                ],
                bugs=[
                    {"id": "bug-1", "title": "Ensure 3D canvas pauses animation on reduced-motion", "severity": "Medium", "resolved": True},
                    {"id": "bug-2", "title": "Handle empty analytics state cleanly for brand new users", "severity": "Low", "resolved": False},
                ],
                github_url="https://github.com/preppilot/preppilot-platform",
                screenshots=["landing-3d-hero.png", "topic-studio-py-c.png"],
                status="in_progress",
                completion_percent=55,
                evaluation="Core architecture verified; focus next on E2E coverage and Gemini prompt persistence.",
            )
        )

        # Major Project 2: GridSense
        db.add(
            Project(
                user_id=user_id,
                slug="major-gridsense",
                title="GridSense — AI Electricity Demand Forecasting & Anomaly Detection",
                category="major",
                description="Time-series ML system forecasting hourly smart-grid electricity demand and flagging anomalous load spikes in real time.",
                problem_statement="Utility microgrids face costly reserve imbalances and undetected meter/transformer anomalies when relying on static load thresholds.",
                objectives=[
                    "Clean and engineer lag, calendar, and weather features from smart-grid time-series datasets",
                    "Train gradient-boosted demand forecaster achieving < 4% MAPE",
                    "Build Isolation Forest + residual z-score anomaly detector",
                    "Serve forecasts via FastAPI and interactive monitoring dashboard",
                ],
                required_concepts=["Time-Series Feature Engineering", "Gradient Boosting", "Anomaly Detection", "Model Evaluation", "FastAPI Serving"],
                tools=["Python", "Pandas", "Scikit-learn", "XGBoost", "FastAPI", "Docker"],
                modules=[
                    {"name": "Dataset Ingestion & Validation", "status": "completed", "owner": "Data"},
                    {"name": "Data Preprocessing & Lag Pipeline", "status": "in_progress", "owner": "ML"},
                    {"name": "Model Development (Forecast + Anomaly)", "status": "in_progress", "owner": "ML"},
                    {"name": "Evaluation & Calibration Report", "status": "pending", "owner": "ML"},
                    {"name": "Inference API", "status": "pending", "owner": "Backend"},
                    {"name": "Live Grid Dashboard", "status": "pending", "owner": "Frontend"},
                    {"name": "Containerized Deployment", "status": "pending", "owner": "DevOps"},
                ],
                milestones=[
                    {"title": "Dataset EDA & Missing Value Imputation", "due": "Week 1", "done": True},
                    {"title": "Baseline Forecaster & Anomaly Scorer", "due": "Week 2", "done": False},
                    {"title": "FastAPI Inference + Dashboard", "due": "Week 3", "done": False},
                    {"title": "Docker Deployment & Drift Alerts", "due": "Week 4", "done": False},
                ],
                tasks=[
                    {"id": "gs-1", "title": "Ingest hourly substation load & temperature CSV", "done": True},
                    {"id": "gs-2", "title": "Engineer 24h/168h rolling lags and holiday flags", "done": False},
                    {"id": "gs-3", "title": "Evaluate RMSE, MAE, MAPE on time-based split", "done": False},
                    {"id": "gs-4", "title": "Expose /predict and /anomalies REST endpoints", "done": False},
                ],
                bugs=[
                    {"id": "gs-bug-1", "title": "Prevent future target leakage in rolling mean window", "severity": "High", "resolved": False},
                ],
                github_url="https://github.com/preppilot/gridsense-ai",
                screenshots=["gridsense-forecast-curve.png"],
                status="in_progress",
                completion_percent=30,
                evaluation="Dataset exploration complete; lag pipeline underway.",
            )
        )

        # 36 Mini-Projects (12 Python, 12 C, 12 AI/ML)
        for slug, title, category, prob, concepts, tools in MINI_PROJECT_BLUEPRINTS:
            db.add(
                Project(
                    user_id=user_id,
                    slug=slug,
                    title=title,
                    category=category,
                    description=prob,
                    problem_statement=prob,
                    objectives=[
                        f"Design clean architecture for {title}",
                        "Implement core logic with boundary checks and unit tests",
                        "Document complexity, usage, and lessons learned",
                    ],
                    required_concepts=concepts,
                    tools=tools,
                    modules=[],
                    milestones=[],
                    tasks=[
                        {"id": f"{slug}-1", "title": "Write problem spec & test cases", "done": False},
                        {"id": f"{slug}-2", "title": "Implement core module", "done": False},
                        {"id": f"{slug}-3", "title": "Verify edge cases & push to GitHub", "done": False},
                    ],
                    bugs=[],
                    github_url="",
                    screenshots=[],
                    status="not_started",
                    completion_percent=0,
                    evaluation="",
                )
            )

    # Seed starter Week 1 assignments only (future weeks' assignments are created when unlocked!)
    if db.query(Assignment).filter(Assignment.user_id == user_id).count() == 0:
        today = datetime.now(timezone.utc).date()
        week1_topics = db.query(Topic).filter(Topic.week_number == 1).limit(4).all()
        t_ids = [t.id for t in week1_topics] + [None] * 4
        starter_assignments = [
            ("Week 1: Two-Pointer & Prefix Sum Problem Set", "DSA", "Solve array optimization problems in O(n) time without nested loops.", "Submit clean Python or C implementations along with time/space complexity justification.", "Medium", (today + timedelta(days=3)).isoformat(), 75, "in_progress", t_ids[0]),
            ("Week 1: Python Fundamentals & Built-in Structures Lab", "Python", "Implement clean data-processing helpers with lists, dicts, and sets plus edge-case checks.", "Submit Python code via Code Lab or assignment text.", "Easy", (today + timedelta(days=5)).isoformat(), 60, "not_started", t_ids[1]),
            ("Week 1: C Compilation, Types & Bitwise Operators Drill", "C", "Write C11 bit-manipulation helpers with strict bounds and overflow awareness.", "Submit C code via Code Lab or assignment text.", "Medium", (today + timedelta(days=4)).isoformat(), 60, "not_started", t_ids[2]),
            ("Week 1: GATE Programming & Complexity Warmup", "GATE", "Trace recursion & asymptotic complexity recurrences on Week 1 GATE CS problems.", "Provide step-by-step recurrence derivations in the text response.", "Medium", (today + timedelta(days=6)).isoformat(), 60, "not_started", t_ids[3]),
        ]
        for title, subj, desc, instr, diff, due, mins, st, tid in starter_assignments:
            db.add(
                Assignment(
                    user_id=user_id,
                    topic_id=tid,
                    week_number=1,
                    title=title,
                    subject=subj,
                    description=desc,
                    instructions=instr,
                    difficulty=diff,
                    due_date=due,
                    estimated_minutes=mins,
                    status=st,
                )
            )

    # Seed starter calendar events if none exist
    if db.query(CalendarEvent).filter(CalendarEvent.user_id == user_id).count() == 0:
        today = datetime.now(timezone.utc).date()
        starter_events = [
            ("Daily DSA & Python Practice Block", "schedule", "DSA", today.isoformat(), "08:30", "10:00", "Two pointers, sliding window, and Python fluency."),
            ("GATE OS & COA Revision Session", "schedule", "GATE", today.isoformat(), "18:00", "19:30", "Virtual memory paging & TLB numerical drills."),
            ("GATE CS Subject Mock Test #1 (OS + Algos)", "mock_test", "GATE", (today + timedelta(days=3)).isoformat(), "10:00", "12:00", "Timed 65-mark mock test with negative marking."),
            ("GridSense Lag Pipeline Milestone", "milestone", "AI/ML", (today + timedelta(days=5)).isoformat(), "16:00", "18:00", "Complete 24h/168h rolling features & validation split."),
            ("B.E. Honours Seminar Review", "exam", "B.E. Honours", (today + timedelta(days=9)).isoformat(), "11:00", "12:30", "Present GridSense anomaly detection architecture."),
        ]
        for title, etype, subj, d, st_t, end_t, desc in starter_events:
            db.add(
                CalendarEvent(
                    user_id=user_id,
                    title=title,
                    event_type=etype,
                    subject=subj,
                    date=d,
                    start_time=st_t,
                    end_time=end_t,
                    description=desc,
                )
            )

    # Welcome notification
    if db.query(Notification).filter(Notification.user_id == user_id).count() == 0:
        db.add(
            Notification(
                user_id=user_id,
                title="Welcome to PrepPilot",
                message="Your workspace is initialized with 5 learning paths, 2 major projects, and 36 mini-projects.",
                category="system",
            )
        )

    db.commit()
