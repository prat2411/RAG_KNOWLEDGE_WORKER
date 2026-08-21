"""Gradio app entrypoint for Hugging Face Spaces deployment."""

import os

from answer import RAGAnswerer, main as run_cli


ANSWERER = RAGAnswerer()


def respond(message: str, history):
    result = ANSWERER.answer_question(message)
    answer = result["answer"]
    sources = result["sources"]
    if not sources:
        return answer

    source_lines = "\n".join([f"- {source}" for source in sources])
    return f"{answer}\n\nSources:\n{source_lines}"


def launch_gradio() -> None:
    import gradio as gr

    demo = gr.ChatInterface(
        fn=respond,
        title="RAG Knowledge Worker",
        description="Ask questions about your knowledge base using Groq-powered retrieval and generation.",
    )

    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("PORT", "7860")),
        share=False,
        show_error=True,
    )


if __name__ == "__main__":
    is_space = bool(os.getenv("SPACE_ID"))
    run_gradio = os.getenv("RUN_GRADIO", "").lower() in {"1", "true", "yes"} or is_space
    if run_gradio:
        try:
            launch_gradio()
        except Exception as exc:
            print(f"Gradio startup failed: {exc}")
            if not is_space:
                print("Falling back to CLI mode.")
                try:
                    run_cli()
                except KeyboardInterrupt:
                    print("\nExiting.")
    else:
        try:
            run_cli()
        except KeyboardInterrupt:
            print("\nExiting.")
