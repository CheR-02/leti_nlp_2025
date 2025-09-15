from collections import defaultdict
from io import StringIO

class TextSearchLemmatizer:
    def __init__(self):
        self.__lemmaText = ""
        self.__ngramDict = dict()

    def read_corpus(self, path):
        with open(path, encoding='utf-8') as f:
            self.__lemmaText = f.read()
            entry_start = self.__lemmaText.find('\n') + 1
            while entry_start != 0:
                entry_end = self.__lemmaText.find('\n\n', entry_start)
                cur_entry = self.__lemmaText[entry_start : entry_end]
                forms = cur_entry.split('\n')
                main_form, word_type = forms[0].split()
                if len(main_form) > 1 and main_form[:2] not in self.__ngramDict:
                    self.__ngramDict[main_form[:2]] = entry_start
                if len(main_form) >= 1 and main_form[:1] not in self.__ngramDict:
                    self.__ngramDict[main_form[:1]] = entry_start
                entry_start = self.__lemmaText.find('\n', entry_end + 2) + 1

    def __get_start_point(self, word):
        if len(word) >= 2 and word[:2] in self.__ngramDict:
            bigram = word[:2]
            next_bigram = bigram[0] + chr(ord(bigram[1]) + 1)
            if next_bigram in self.__ngramDict:
                return self.__ngramDict[bigram], self.__ngramDict[next_bigram]
            else:
                return self.__ngramDict[bigram], -1
        elif word[:1] in self.__ngramDict:
            unigram = word[:1]
            next_unigram = unigram + chr(ord(unigram) + 1)
            if next_unigram in self.__ngramDict:
                return self.__ngramDict[unigram], self.__ngramDict[next_unigram]
            else:
                return self.__ngramDict[unigram], -1
        else:
            return 1, -1

    def get_lemma(self, word):
        res = StringIO()
        res.write('{')
        start_idx, end_idx = self.__get_start_point(word)
        start_idx -= 1
        word_idx = self.__lemmaText.find('\n' + word + '\n', start_idx, end_idx)
        if word_idx == -1:
            main_form_idx = self.__lemmaText.find('\n' + word + ' ', start_idx, end_idx)
            if main_form_idx == -1: # search failure
                word_idx = self.__lemmaText.find('\n' + word + '\n')
                if word_idx == -1:
                    main_form_idx = self.__lemmaText.find('\n' + word + ' ')  # try again on whole dict
                    if main_form_idx == -1 : # failure again
                        return "{UNDEF: not found}"
                    else:
                        word_idx = main_form_idx
            else:
                word_idx = main_form_idx
        main_form_pos = self.__lemmaText.rfind(' ', 0, word_idx + len(word) + 2) #find space in main form line
        main_form_begin = self.__lemmaText.rfind('\n', 0, main_form_pos) + 1
        main_form = self.__lemmaText[main_form_begin : main_form_pos]
        word_type = self.__lemmaText[main_form_pos + 1 : self.__lemmaText.find('\n', main_form_pos)]
        return f"{{{word_type.upper()}: {main_form}}}"


class DictLemmatizer:
    def __init__(self, use_options):
        if use_options:
            self.__lemmaDict = defaultdict(lambda: defaultdict(list))
        else:
            self.__lemmaDict = defaultdict(defaultdict)
        self.__use_options = use_options

    def read_corpus(self, path):
        with open(path, encoding='utf-8') as f:
            content = f.read()
            entry_start = content.find('\n') + 1
            while entry_start != 0:
                entry_end = content.find('\n\n', entry_start)
                cur_entry = content[entry_start : entry_end]
                forms = cur_entry.split('\n')
                main_form, word_type = forms[0].split()
                if self.__use_options:
                    self.__lemmaDict[main_form][word_type.upper()].append(main_form)
                    for form in forms[1:]:
                        self.__lemmaDict[form][word_type.upper()].append(main_form)
                else:
                    if main_form not in self.__lemmaDict:
                        self.__lemmaDict[main_form][word_type.upper()] = main_form
                    for form in forms[1:]:
                        if form not in self.__lemmaDict:
                            self.__lemmaDict[form][word_type.upper()] = main_form
                entry_start = content.find('\n', entry_end + 2) + 1

    def get_lemma(self, word):
        res = StringIO()
        res.write('{')
        if word not in self.__lemmaDict:
            res.write("UNDEF: not found}")
            return res.getvalue()
        for word_type in self.__lemmaDict[word]:
            res.write(f"{word_type}:")
            if self.__use_options:
                for form in self.__lemmaDict[word][word_type]:
                    res.write(form + '|')
                res.seek(res.tell() - 1)
                res.write(" ")
            else:
                res.write(self.__lemmaDict[word][word_type] + ' ')
        res.seek(res.tell() - 1)
        res.write("}")
        return res.getvalue()


def lemmatize(lemmatizer):
    print('reading corpus')
    lemmatizer.read_corpus('processed_corpus.txt')
    print('your input:')
    text = input()
    puncts = (',', '.', '?', '!', '.', ':', ';', '(', ')', '"', '«', '»', '–', '—')
    while len(text) > 0:
        text = text.lower().replace('ё', 'е')
        res = StringIO()
        for char in puncts:
            text = text.replace(char, '')
        words = text.split()
        words = [word for word in words if len(word) > 0] # ignore empty substrings just in case
        for word in words:
            res.write(word + ' ')
            res.write(lemmatizer.get_lemma(word) + ' ')
        print(res.getvalue())
        text = input()