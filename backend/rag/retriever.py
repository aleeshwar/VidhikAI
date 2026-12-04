import logging
import re
from collections import Counter, defaultdict
from functools import lru_cache
from math import log1p

import faiss
import numpy as np

from rag.embeddings import LEGAL_EMBEDDING_MODEL, encode_text
from rag.vectorstore import load_index

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def legal_corpus():
    index, docs = load_index()
    postings = defaultdict(list)
    for position, document in enumerate(docs):
        # Index the question and answer so case names and section numbers can match either.
        for term, count in Counter(re.findall(r"\w+", document.casefold())).items():
            postings[term].append((position, count))
    return index, docs, postings


def lexical_matches(query, docs, postings, limit):
    scores = Counter()
    for term in sorted(set(re.findall(r"\w+", query.casefold()))):
        matches = postings.get(term, ())
        if not matches:
            continue
        weight = log1p((len(docs) - len(matches) + 0.5) / (len(matches) + 0.5))
        for position, count in matches:
            scores[position] += weight * (count / (count + 1))
    return [position for position, _ in scores.most_common(limit)]


def retrieve(query, top_k=5):
    index, docs, postings = legal_corpus()
    lexical = lexical_matches(query, docs, postings, top_k * 2)
    keywords = list(dict.fromkeys(docs[position] for position in lexical))
    try:
        query_vector = np.asarray(encode_text([query], model=LEGAL_EMBEDDING_MODEL), dtype=np.float32)
        faiss.normalize_L2(query_vector)
        _, indices = index.search(query_vector, top_k * 2)
    except (ImportError, OSError, RuntimeError, ValueError):
        logger.warning("Consult embeddings unavailable. Using keyword retrieval.", exc_info=True)
        return keywords[:top_k]
    dense = [docs[position] for position in indices[0] if 0 <= position < len(docs)]

    # Reserve some context for names and statutory terms found by keyword search.
    keyword_slots = (top_k + 1) // 2
    ranked = keywords[:keyword_slots] + dense + keywords[keyword_slots:]
    return list(dict.fromkeys(ranked))[:top_k]
