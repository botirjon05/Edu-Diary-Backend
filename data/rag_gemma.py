#!/usr/bin/env python3
import argparse
import os
from typing import List

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from langchain.chains import RetrievalQA


def build_retriever(persist_directory: str, embedding_model: str, k: int):
    embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
    vectordb = Chroma(persist_directory=persist_directory, embedding_function=embeddings)
    return vectordb.as_retriever(search_kwargs={"k": k})


def build_llm(model: str, temperature: float):
    return Ollama(model=model, temperature=temperature)


def build_chain(retriever, llm):
    prompt = PromptTemplate(
        input_variables=["question", "context"],
        template=(
            "You are a helpful assistant that answers questions using the provided context.\n"
            "If the answer is not in the context, say you don't know.\n\n"
            "Question: {question}\n\nContext:\n{context}"
        ),
    )
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=True,
    )
    return chain


def run_query(chain, question: str):
    result = chain.invoke({"query": question})
    answer = result.get("result", "")
    sources: List[str] = []
    for doc in result.get("source_documents", []) or []:
        # Prefer to show a compact source preview
        meta = doc.metadata or {}
        source = meta.get("source") or meta.get("file_path") or "unknown"
        preview = doc.page_content[:160].replace("\n", " ")
        sources.append(f"- {os.path.basename(source)}: {preview}")
    return answer, sources


def main():
    parser = argparse.ArgumentParser(description="RAG over Chroma using Gemma via Ollama")
    parser.add_argument("question", nargs="?", default=None, help="Question to ask")
    parser.add_argument("--persist-dir", default="chroma_db", help="Chroma persist directory")
    parser.add_argument("--embedding-model", default="sentence-transformers/all-MiniLM-L6-v2", help="HF embedding model")
    parser.add_argument("--model", default="gemma2:2b", help="Ollama model name, e.g., gemma2:2b")
    parser.add_argument("--k", type=int, default=4, help="Top-k documents to retrieve")
    parser.add_argument("--temperature", type=float, default=0.1, help="LLM temperature")
    args = parser.parse_args()

    retriever = build_retriever(args.persist_dir, args.embedding_model, args.k)
    llm = build_llm(args.model, args.temperature)
    chain = build_chain(retriever, llm)

    if args.question:
        answer, sources = run_query(chain, args.question)
        print("\nAnswer:\n" + answer)
        if sources:
            print("\nSources:")
            for s in sources:
                print(s)
    else:
        # REPL mode
        print("RAG ready. Ask questions (Ctrl+C to exit).\n")
        try:
            while True:
                q = input("?>> ").strip()
                if not q:
                    continue
                answer, sources = run_query(chain, q)
                print("\n" + answer + "\n")
                if sources:
                    print("Sources:")
                    for s in sources:
                        print(s)
                    print()
        except KeyboardInterrupt:
            print("\nBye")


if __name__ == "__main__":
    main()
