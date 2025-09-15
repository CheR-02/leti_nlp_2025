from timeit import default_timer
from lemmatize import TextSearchLemmatizer, DictLemmatizer

def time_init():
    iters = 10
    path = 'processed_corpus.txt'
    test_dict = DictLemmatizer(False)
    t1 = default_timer()
    for _ in range(iters):
        test_dict.read_corpus(path)
    t2 = default_timer()
    print("Dict:", (t2 - t1) / iters)
    test_dict = DictLemmatizer(True)
    t1 = default_timer()
    for _ in range(iters):
        test_dict.read_corpus(path)
    t2 = default_timer()
    print("Dict with ambiguity:", (t2 - t1) / iters)
    test_dict = TextSearchLemmatizer()
    t1 = default_timer()
    for _ in range(iters):
        test_dict.read_corpus(path)
    t2 = default_timer()
    print("TextSearch:", (t2 - t1) / iters)

def time_lemmatization():
    puncts = (',', '.', '?', '!', '.', ':', ';', '(', ')', '"', '«', '»', '–', '—')
    with open('sample_text.txt', encoding='utf-8') as f:
        text = f.read()
        text = text.lower().replace('ё', 'е')
        for punct in puncts:
            text = text.replace(punct, '')
        words = text.split()
        words = list(word for word in words if len(word) > 0)

        path = 'processed_corpus.txt'
        test_dict = DictLemmatizer(False)
        test_dict.read_corpus(path)
        t1 = default_timer()
        for word in words:
            test_dict.get_lemma(word)
        t2 = default_timer()
        print("Dict:", (t2 - t1))
        test_dict = DictLemmatizer(True)
        test_dict.read_corpus(path)
        t1 = default_timer()
        for word in words:
            test_dict.get_lemma(word)
        t2 = default_timer()
        print("Dict with ambiguity:", (t2 - t1))
        test_dict = TextSearchLemmatizer()
        test_dict.read_corpus(path)
        t1 = default_timer()
        for word in words:
            test_dict.get_lemma(word)
        t2 = default_timer()
        print("TextSearch:", (t2 - t1))


if __name__ == '__main__':
    time_lemmatization()
