#from googlesearch import search

def web_search(query):
    results = []
    for url in search(query, num_results=3):
        results.append(url)
    return results
