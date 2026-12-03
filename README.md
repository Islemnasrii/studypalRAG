🎓 **StudyPAL: Your Personal AI Tutor (RAG & Multimodal)**

**StudyPAL** is a local, offline AI Tutor designed to help students revise their course materials.
Built with Streamlit, LangChain, and Ollama, it uses Retrieval-Augmented Generation (RAG) to answer 
questions strictly based on uploaded PDFs, providing accurate page citations to eliminate hallucinations.

✨ **Features**
📚 **RAG Pipeline:** Upload course PDFs, and the tutor will chunk, embed, and retrieve context to answer questions accurately.

🔍 **Multimodal Understanding:** Attach screenshots of diagrams, math equations, or graphs.
The vision model will read them and explain the concepts.

🎯 **Anti-Hallucination Prompting:** The tutor is strictly instructed to base its answers on the 
provided context and honestly state when information is missing. It also provides page-level citations.

🎀 **Aesthetic UI:** A completely customized Streamlit frontend featuring a "Soft Academia" aesthetic.

🔒 **100% Local & Private:** Runs entirely on your machine using quantized models via Ollama. No data is sent to external servers.
