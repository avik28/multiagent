import chromadb
from chromadb.utils import embedding_functions
from rapidfuzz import fuzz
import hashlib

# -------- EMBEDDING SETUP --------
embedding_function = embedding_functions.DefaultEmbeddingFunction()

client = chromadb.Client(
    chromadb.config.Settings(
        persist_directory="./chroma_db"
    )
)

collection = client.get_or_create_collection(
    name="problems",
    embedding_function=embedding_function
)


# -------- NORMALIZE TEXT --------
def normalize(text):
    return " ".join(text.lower().split())


# -------- FIND SIMILAR (HYBRID) --------
def find_similar(plan, top_k=3):

    plan_norm = normalize(plan)

    # STEP 1: get candidates from Chroma
    results = collection.query(
        query_texts=[plan_norm],
        n_results=top_k
    )

    if not results["documents"] or len(results["documents"][0]) == 0:
        return None

    candidates = []

    # STEP 2: re-rank using RapidFuzz
    for i in range(len(results["documents"][0])):

        stored_plan = results["documents"][0][i]
        metadata = results["metadatas"][0][i]

        stored_plan_norm = normalize(stored_plan)

        score = fuzz.ratio(plan_norm, stored_plan_norm) / 100

        candidates.append({
            "score": score,
            "plan": stored_plan,
            "problem": metadata["problem"],
            "code": metadata["code"],
            "tests": metadata["tests"],
            "explanation": metadata["explanation"],
            "language": metadata["language"]
        })

    # STEP 3: sort by fuzzy score
    candidates.sort(key=lambda x: x["score"], reverse=True)

    # return best match ONLY (LLM will verify later)
    return candidates[0] if candidates else None


# -------- STORE --------
def store(problem, plan, tests, code, explanation, language):

    uid = hashlib.md5((problem + plan).encode()).hexdigest()

    collection.add(
        documents=[normalize(plan)],  # 🔥 store normalized plan
        metadatas=[{
            "problem": problem,
            "plan": plan,
            "tests": tests,
            "code": code,
            "explanation": explanation,
            "language": language
        }],
        ids=[uid]
    )
