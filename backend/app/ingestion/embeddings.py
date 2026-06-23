from langchain_community.embeddings import HuggingFaceEmbeddings


def get_embedding_function():
    return HuggingFaceEmbeddings(model_name="nomic-ai/nomic-embed-text-v1.5")
