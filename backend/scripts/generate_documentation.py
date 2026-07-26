from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def create_doc():
    doc = Document()

    # Title
    title = doc.add_heading('AI Research Assistant', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle = doc.add_paragraph('Comprehensive System Architecture & Technical Documentation')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Insert AI Concept Image
    ai_img_path = r"C:\Users\colli\.gemini\antigravity\brain\60cd3547-eb6a-4d9f-aedf-c6c4e94e7b9a\ai_processing_1784143596215.png"
    if os.path.exists(ai_img_path):
        p_img1 = doc.add_paragraph()
        p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p_img1.add_run()
        run.add_picture(ai_img_path, width=Inches(5.0))
        caption = doc.add_paragraph("Figure 1: AI Data Extraction Concept")
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.style = 'Caption'

    # 1. Executive Summary
    doc.add_heading('1. Executive Summary', level=1)
    doc.add_paragraph(
        "The AI Research Assistant is an advanced, full-stack web application designed to accelerate academic "
        "and scientific research. By leveraging state-of-the-art Large Language Models (LLMs) via the LangChain "
        "framework and the Groq API (specifically Llama-3), the platform provides researchers with automated "
        "insights, structured methodology extraction, context-aware Q&A, and holistic literature reviews from "
        "their uploaded PDF documents. This document outlines the technical design, system workflow, and core "
        "methodologies of the platform."
    )

    # 2. Technology Stack
    doc.add_heading('2. Detailed Technology Stack', level=1)
    
    frontend_p = doc.add_paragraph(style='List Bullet')
    frontend_p.add_run('Frontend Architecture: ').bold = True
    frontend_p.add_run(
        "Built on React 18 with TypeScript and Vite. It utilizes TailwindCSS for a highly customized "
        "dark/light neo-brutalism design system. Navigation is handled by React-Router-Dom. Complex diagramming "
        "is powered by ReactFlow (@xyflow/react), allowing for interactive, pan-and-zoom capable flowcharts. "
        "Lucide-React provides modern SVG iconography."
    )
    
    backend_p = doc.add_paragraph(style='List Bullet')
    backend_p.add_run('Backend Infrastructure: ').bold = True
    backend_p.add_run(
        "Built on Python 3 and FastAPI, served via Uvicorn for asynchronous, high-performance API endpoints. "
        "PDF ingestion is managed by PyPDF2 and PDFPlumber, which parse textual data from academic papers into "
        "structured Python dictionaries. State management is handled through an in-memory JSON database (`papers_db.json`)."
    )

    ai_p = doc.add_paragraph(style='List Bullet')
    ai_p.add_run('AI & Machine Learning: ').bold = True
    ai_p.add_run(
        "Powered by the LangChain framework to orchestrate prompt templates and LLM chains. The core inference "
        "engine is the Groq Cloud API, specifically utilizing the Llama-3 (8b/70b) models. This ensures blazing-fast "
        "token generation, essential for real-time chat and instantaneous summary synthesis."
    )

    # 3. System Architecture & Workflow Diagram
    doc.add_heading('3. System Workflow & Architecture', level=1)
    doc.add_paragraph(
        "The application follows a strictly decoupled client-server architecture. The frontend handles state, "
        "caching, and visualization, while the FastAPI backend handles computationally heavy extraction and AI "
        "orchestration."
    )
    
    # Insert Architecture Diagram Image
    arch_img_path = r"C:\Users\colli\.gemini\antigravity\brain\60cd3547-eb6a-4d9f-aedf-c6c4e94e7b9a\architecture_diagram_1784143582412.png"
    if os.path.exists(arch_img_path):
        p_img2 = doc.add_paragraph()
        p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run2 = p_img2.add_run()
        run2.add_picture(arch_img_path, width=Inches(6.0))
        caption2 = doc.add_paragraph("Figure 2: System Architecture & Data Flow")
        caption2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption2.style = 'Caption'

    doc.add_heading('3.1 Step-by-Step Data Flow', level=2)
    flow_steps = [
        ("Ingestion", "The user uploads a PDF via the React Dashboard. Axios sends a multi-part form POST request to the `/api/upload` FastAPI endpoint."),
        ("Parsing", "FastAPI uses PyPDF2 to extract raw text and metadata. The text is truncated (e.g., first 3000-10000 characters depending on the task) to fit context windows efficiently."),
        ("Storage", "The extracted data is assigned a UUID and saved in the local JSON database (`papers_db.json`), allowing immediate retrieval without re-parsing."),
        ("AI Orchestration", "When the user requests a feature (e.g., Summary), FastAPI calls `llm_service.py`. LangChain constructs a highly specific prompt template combining the user's request with the paper's context block."),
        ("Inference", "The prompt is sent to the Groq API. Llama-3 streams back the response, ensuring JSON structural compliance where necessary (e.g., Citations)."),
        ("Visualization", "React consumes the JSON response and dynamically mounts the appropriate UI tab (e.g., rendering a ReactFlow canvas for methodology nodes).")
    ]

    for title, desc in flow_steps:
        p = doc.add_paragraph(style='List Number')
        p.add_run(title + ": ").bold = True
        p.add_run(desc)

    # 4. Prompt Engineering & AI Methodologies
    doc.add_heading('4. Advanced LLM Methodologies', level=1)
    
    doc.add_heading('4.1 Context-Aware Anti-Hallucination Routing', level=2)
    doc.add_paragraph(
        "A critical challenge in LLM applications is hallucination. To combat this, the system uses "
        "Strict Contextual Prompting. For example, in the Citation Generator, the LLM is fed the exact first "
        "3,000 characters of the paper alongside the instruction: 'If the publication year or journal name "
        "cannot be reasonably found in the context, do NOT hallucinate them. Use standard conventions for missing "
        "information (e.g., \"n.d.\").'"
    )
    
    doc.add_heading('4.2 Structured JSON Extraction', level=2)
    doc.add_paragraph(
        "For features like the Methodology Visualizer, raw text is insufficient. LangChain forces the Groq API "
        "to output strict, minified JSON payloads representing visual nodes (e.g., `[{\"label\": \"Data Collection\", "
        "\"description\": \"...\"}]`). A custom parsing layer strips markdown artifacts and validates the structure "
        "before sending it to ReactFlow."
    )

    # 5. Core Application Modules
    doc.add_heading('5. Core Application Modules', level=1)
    
    features = [
        ("Smart Summaries", "Generates an 'Executive Summary' (high-level synthesis) and a 'Technical Summary' (deep dive into metrics, algorithms, and empirical results)."),
        ("Interactive Paper Chat", "A conversational interface. The LLM is injected with system prompts that restrict its knowledge base entirely to the uploaded paper's text."),
        ("Methodology Flowchart", "Extracts the procedural steps of the research and dynamically generates an interactive ReactFlow diagram. The canvas has custom dark mode CSS and sticky zoom controls."),
        ("Research Gaps & Datasets", "Automatically scans the text to identify limitations acknowledged by the authors, as well as distinct datasets utilized or referenced."),
        ("Citation Generation", "Formats the paper's metadata into accurate IEEE, APA, MLA, Chicago, and BibTeX citations based on the actual PDF context."),
        ("Global Literature Review", "A uniquely powerful feature that concatenates the context of ALL uploaded papers in the database. The AI synthesizes this multi-document context to find overarching themes, common methodologies, and broader scientific consensus.")
    ]

    for title, desc in features:
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(title + ": ").bold = True
        p.add_run(desc)
        
    # 6. UI/UX and Theming
    doc.add_heading('6. UI/UX and Theming Implementation', level=1)
    doc.add_paragraph(
        "The application implements a custom 'Neo-Brutalism' design language. It supports dynamic Light and Dark mode "
        "toggling via CSS Variables (`--theme-bg`, `--theme-card`, etc.) mapped in Tailwind. Transitions are buttery "
        "smooth (300ms), and scrollbars are heavily customized. Crucially, third-party libraries like ReactFlow are "
        "CSS-overridden to perfectly match the dark mode palette, ensuring invisible icons or harsh white boxes do not "
        "disrupt the user experience."
    )

    # Save
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'AI_Research_Assistant_Documentation.docx')
    doc.save(output_path)
    print(f"Documentation saved to {output_path}")

if __name__ == "__main__":
    create_doc()
