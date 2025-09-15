def process_corpus(input_lines):
    entries = []
    current_entry = []
    in_entry = False

    for line in input_lines:
        line = line.rstrip('\n').lower().replace('ё', 'е') # lower key, removing letter 'yo'

        if line.isdigit(): # found new entry number
            if in_entry:
                entries.append(current_entry)
            current_entry = []
            in_entry = True

        elif in_entry:
            if len(current_entry) == 0: # first line with main form
                main_form_line = line.replace('\t', ' ')
                if ',' in main_form_line: # remove all grammatical data
                    main_form_line = main_form_line.split(',')[0] # apart from tag
                if main_form_line.count(' ') > 1: # sometimes space is used instead of comma in the dict
                    main_form_line = ' '.join(main_form_line.split()[0:2])
                current_entry.append(main_form_line)
            else:
                if '\t' in line:
                    line = line.split('\t')[0]
                current_entry.append(line)

        elif line == '': # last line
            if in_entry:
                entries.append(current_entry)
                current_entry = []
                in_entry = False

    if in_entry:
        entries.append(current_entry)

    return entries

# Read input file
input_filename = 'dict.opcorpora.txt'
output_filename = 'processed_corpus.txt'

with open(input_filename, 'r', encoding='utf-8') as f:
    lines = f.readlines()

processed_entries = process_corpus(lines)

# alphabetical sort
processed_entries.sort(key=lambda entry: entry[0].lower())

for idx, entry in enumerate(processed_entries, start=1):
    entry.insert(0, str(idx))

with open(output_filename, 'w', encoding='utf-8') as outfile:
    for entry in processed_entries:
        entry_text = '\n'.join(entry)
        outfile.write(entry_text + '\n')