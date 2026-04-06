def search(ST, data, query, k):
    """Embed a query and return the closest matches."""
    embedded_query = ST.encode(query)
    scores, retrieved_examples = data.get_nearest_examples( #compare the query to the embeddings
        "embeddings", # column name in the dataset
        embedded_query, # query to embed
        k=k, # number of documents to retrieve
    )
    return scores, retrieved_examples # return the scores and the retrieved examples