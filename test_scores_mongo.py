from search_mongo import search

related = [
    "What is the difference between 3NF and BCNF?",
    "What is a transitive dependency?",
    "Why does the Teaching example violate BCNF?",
    "What are the ACID properties?",
    "What is a lossless decomposition?",
    "What is an update anomaly?",
]
unrelated = [
    "Who won the IPL?",
    "What is a random forest algorithm?",
    "What is a deadlock in operating systems?",
    "How to cook biryani?",
    "Why do we need oxygen?",
]

for title, qs in [("RELATED", related), ("UNRELATED", unrelated)]:
    print("\n" + title)
    for q in qs:
        res = search(q, top_k=1)
        if res:
            score, ch = res[0]
            print(f"{score:.2f}  pages {ch['page']}-{ch['page_end']}  {q}")
        else:
            print(f"----  no result  {q}")