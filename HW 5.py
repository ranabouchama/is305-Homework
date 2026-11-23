import csv
from collections import Counter
from lxml import etree

# start up
with open('/mnt/user-data/uploads/hamlet-tei.xml', 'r', encoding='utf-8') as f:
    xmlstring = f.read()

# cant use str, use bytes
tree = etree.fromstring(xmlstring.encode('utf-8'))
ns = {'tei': 'http://www.tei-c.org/ns/1.0'}

print(tree.xpath('//tei:titleStmt/tei:author/text()', namespaces=ns))

# problem 1
titles = tree.xpath('//tei:title/text()', namespaces=ns)
print(len(titles))   # 7

# problem 2
q1rusul = tree.xpath('//tei:titleStmt/tei:title/text()', namespaces=ns)
print(q1rusul)
print(len(q1rusul))  # 3

# problem 3
divtypes = tree.xpath('//tei:div/@type', namespaces=ns)
alldivtypes = Counter(divtypes)
print(alldivtypes)

"""
problem 4: discussion question

Basically, the counter keeps tracks of all the div types which catalogue the different
aspects of the play. One for "play", five for "act" and twenty for "scene". These are all nested within
each other. So, there is a play div that all of the text falls under, 5 sub-categories for the acts, and 20 
within those for the text that belongs to specific scenes. Overall, this tells us that Hamlet is one play overall, 
that there are 5 main acts of Hamlet and that there are 20 scenes within it. 

"""

# problem 5a
scenes = tree.xpath('//tei:div[@type="scene"]', namespaces=ns)
print(scenes[:2])
print(len(scenes))

# 5b
for scene in scenes:
    s_type = scene.xpath('./@type', namespaces=ns)[0]
    s_n = scene.xpath('./@n', namespaces=ns)[0]
    print(f"{s_type}: {s_n}")

# 5c
for scene in scenes:
    s_type = scene.xpath('./@type', namespaces=ns)[0]
    s_n = scene.xpath('./@n', namespaces=ns)[0]
    a_type = scene.xpath('../@type', namespaces=ns)[0]
    a_n = scene.xpath('../@n', namespaces=ns)[0]
    print(f"{a_type}: {a_n} {s_type}: {s_n}")

# problem 6
allpeople = tree.xpath('//tei:listPerson/tei:person', namespaces=ns)

# 6b
def check_results(xpathresult, missing_value):
    assert len(xpathresult) <= 1, "xpath result > 1"
    if len(xpathresult) == 1:
        return xpathresult[0]
    return missing_value

# 6c
for person in allpeople:
    pid = check_results(person.xpath('./@xml:id'), 'MissingID')
    status = check_results(person.xpath('./tei:socecStatus/text()', namespaces=ns), 'MissingStatus')
    occupation = check_results(person.xpath('./tei:occupation/text()', namespaces=ns), 'MissingOccupation')
    print(pid, status, occupation)

# problem 7
headers = ['id', 'status', 'occupation']
rows = []
for person in allpeople:
    pid = check_results(person.xpath('./@xml:id'), 'MissingID')
    status = check_results(person.xpath('./tei:socecStatus/text()', namespaces=ns), 'MissingStatus')
    occupation = check_results(person.xpath('./tei:occupation/text()', namespaces=ns), 'MissingOccupation')
    rows.append([pid, status, occupation])

with open('hamlet_people.csv', 'w', newline='', encoding='utf-8') as outfile:
    writer = csv.writer(outfile)
    writer.writerow(headers)
    writer.writerows(rows)
