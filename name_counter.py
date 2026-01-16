import requests
import time
import pandas as pd

def main():

    #Collecting first and last names from game files # Note to future self, rember to use references to the raw files :D
    response = requests.get('https://raw.githubusercontent.com/jasonrohrer/OneLife/refs/heads/master/server/firstNames.txt')
    all_first_names = response.text.splitlines()

    response = requests.get('https://raw.githubusercontent.com/jasonrohrer/OneLife/refs/heads/master/server/lastNames.txt')
    all_last_names = response.text.splitlines()

    base_url = 'http://publicdata.onehouronelife.com/publicLifeLogData/lifeLog_bigserver2.onehouronelife.com/'
    response = requests.get(base_url)

     #Collect all parts of the page with references:
    links = [i for i in response.text.split() if i.startswith('href')]

    #compress links removing html boilerplate
    links = [i.split('>')[1].split('<')[0] for i in links]

    #store only the links with names in it
    links = [i for i in links if 'names' in i]

    #Record how many files that have been searched throgh
    counter = 0

    first_names = {}

    last_names = {'NoName':0}

    #Problems:
    #1) Track people with no last names
    #2) Track the no last names with multiple names, ex) King no-lastname and and King II could both occur in the same no-lastname fam

    for link in links:
        counter += 1

        print(f'file: {counter}/{len(links)}')

        #getting the individual txt file
        response = requests.get(base_url + link)
        text = response.text.splitlines()

        for line in text:

            split_line = line.split()

            if not split_line:
                continue
            if split_line[-1] in ('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'):
                split_line.pop()
            if len(split_line) == 2:
                first_names.setdefault(split_line[1], 0)
                first_names[split_line[1]] += 1

                if split_line[1] == 'EVE':
                    last_names['NoName'] += 1

            elif len(split_line) > 2:
                first_names.setdefault(split_line[1], 0)
                first_names[split_line[1]] += 1

                if split_line[1] == 'EVE':
                    last_names.setdefault(split_line[2], 0)
                    last_names[split_line[2]] += 1

    #sorting by frequency, thanks : https://stackoverflow.com/questions/613183/how-do-i-sort-a-dictionary-by-value
    sorted_first_names = {k: v for k, v in sorted(first_names.items(), key=lambda item: item[1], reverse=True)}
    sorted_last_names = {k: v for k, v in sorted(last_names.items(), key=lambda item: item[1], reverse=True)}

    df = pd.DataFrame(columns=['First Name', 'First Name Frequency', 'Last Name', 'Last Name Frequency'])

    print(sorted_last_names)

    df['First Name'] = sorted_first_names.keys()
    df['First Name Frequency'] = sorted_first_names.values()

    #pd.series needed becuase there are substantially less last names compared to first names
    df['Last Name'] = pd.Series(sorted_last_names.keys())
    df['Last Name Frequency'] = pd.Series(sorted_last_names.values())

    df.to_csv('names.csv', index=False)


    for first_name in all_first_names:
        if first_name not in first_names:
            with open('NeverUsedFirstNames.txt', 'a') as file:
                file.write(first_name + '\n')

    for last_name in all_last_names:
        if last_name not in last_names:
            with open('NeverUsedLastNames.txt', 'a') as file:
                file.write(last_name + '\n')




main()